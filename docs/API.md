# API REST

Endpoints iniciales: `/api/users/`, `/api/roles/`, `/api/vehicles/`. Documentación Swagger en `/api/docs/`.


## Clientes v0.6

Endpoints internos protegidos por permisos:

```txt
/api/customers/
/api/customer-notes/
/api/customer-interests/
```

Permisos requeridos:

```txt
customers.view para listar/ver clientes.
customers.manage para crear, editar, notas e intereses.
```
