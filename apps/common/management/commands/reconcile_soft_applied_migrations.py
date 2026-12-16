"""ES: Registra como aplicadas solo las migraciones cuyo esquema ya existe completo en la base.

EN: Records as applied only the migrations whose schema already fully exists in the database.

Caso real: una base restaurada o creada por una instalación anterior contiene, por ejemplo,
la tabla accounts_clientinvitation pero su historial no registra la migración que la crea;
«migrate» falla con «already exists». Este comando compara tablas, columnas, índices y
restricciones; si TODO existe, registra la migración sin ejecutar SQL. Si falta algo, no hace
nada y «migrate» informa el problema. Nunca borra ni modifica datos.

Real case: a database restored or created by a previous install contains, e.g., the
accounts_clientinvitation table but its history lacks the migration creating it; «migrate»
fails with «already exists». This command compares tables, columns, indexes and constraints;
if ALL exist it records the migration without running SQL. Otherwise it does nothing and
«migrate» reports the problem. It never deletes or changes data.
"""

from __future__ import annotations

from django.core.management.base import BaseCommand
from django.db import DEFAULT_DB_ALIAS, connections, migrations
from django.db.migrations.executor import MigrationExecutor

# ES: Operaciones verificables por introspección; cualquier otra impide registrar la migración.
# EN: Operations verifiable through introspection; any other blocks recording the migration.
NO_DATABASE_EFFECT = (migrations.AlterModelOptions, migrations.AlterModelManagers)


class Command(BaseCommand):
    """ES: Concilia el historial de migraciones con un esquema ya existente. EN: Reconciles history with existing schema."""

    help = "Registra migraciones cuyo esquema ya existe completo (sin ejecutar SQL ni tocar datos)."

    def add_arguments(self, parser):
        parser.add_argument("--database", default=DEFAULT_DB_ALIAS)
        parser.add_argument("--dry-run", action="store_true", help="Solo informa; no registra nada.")

    def handle(self, *args, **options):
        connection = connections[options["database"]]
        executor = MigrationExecutor(connection)
        graph = executor.loader.graph
        plan = executor.migration_plan(graph.leaf_nodes())
        if not plan:
            return
        with connection.cursor() as cursor:
            existing_tables = set(connection.introspection.table_names(cursor))
        if not existing_tables:
            return
        applied = set(executor.loader.applied_migrations)
        recorded = 0
        for migration, backwards in plan:
            key = (migration.app_label, migration.name)
            if backwards or key in applied:
                continue
            parents = graph.node_map[key].parents
            if not all((parent.key if hasattr(parent, "key") else parent) in applied for parent in parents):
                continue
            if not self._schema_present(executor, connection, key, migration, existing_tables):
                continue
            if not options["dry_run"]:
                executor.recorder.record_applied(*key)
            applied.add(key)
            recorded += 1
            self.stdout.write(
                f"[VINOVA] Migración {key[0]}.{key[1]}: su esquema ya existía completo; "
                f"se registró como aplicada sin ejecutar SQL.{' (simulación)' if options['dry_run'] else ''}"
            )
        if recorded:
            self.stdout.write(f"[VINOVA] {recorded} migración(es) conciliada(s) con el esquema existente.")

    @staticmethod
    def _schema_present(executor, connection, key, migration, existing_tables) -> bool:
        """ES: True solo si cada operación ya está reflejada en la base. EN: True only if every operation is reflected."""

        state_apps = executor.loader.project_state(key, at_end=True).apps
        introspection = connection.introspection
        found = False
        with connection.cursor() as cursor:

            def table_facts(table):
                columns = {column.name for column in introspection.get_table_description(cursor, table)}
                constraints = set(introspection.get_constraints(cursor, table))
                return columns, constraints

            def field_present(model, field) -> bool:
                if field.many_to_many:
                    through = field.remote_field.through
                    return (not through._meta.auto_created) or through._meta.db_table in existing_tables
                if not field.column:
                    return True
                columns, _ = table_facts(model._meta.db_table)
                return field.column in columns

            for operation in migration.operations:
                if isinstance(operation, NO_DATABASE_EFFECT):
                    continue
                if isinstance(operation, migrations.CreateModel):
                    model = state_apps.get_model(migration.app_label, operation.name)
                    if model._meta.proxy or not model._meta.managed:
                        continue
                    table = model._meta.db_table
                    if table not in existing_tables:
                        return False
                    columns, constraints = table_facts(table)
                    if any(field.column and field.column not in columns for field in model._meta.local_fields):
                        return False
                    if any(not field_present(model, field) for field in model._meta.local_many_to_many):
                        return False
                    names = [index.name for index in model._meta.indexes] + [item.name for item in model._meta.constraints]
                    if any(name not in constraints for name in names):
                        return False
                    found = True
                elif isinstance(operation, migrations.AddField):
                    model = state_apps.get_model(migration.app_label, operation.model_name)
                    if model._meta.db_table not in existing_tables:
                        return False
                    if not field_present(model, model._meta.get_field(operation.name)):
                        return False
                    found = True
                elif isinstance(operation, (migrations.AddIndex, migrations.AddConstraint)):
                    model = state_apps.get_model(migration.app_label, operation.model_name)
                    if model._meta.db_table not in existing_tables:
                        return False
                    item = getattr(operation, "index", None) or getattr(operation, "constraint", None)
                    _, constraints = table_facts(model._meta.db_table)
                    if item.name not in constraints:
                        return False
                    found = True
                else:
                    return False
        return found
