from django.db import migrations, models
import django.db.models.deletion


def backfill_customer_snapshots(apps, schema_editor):
    SaleRecord = apps.get_model("sales", "SaleRecord")
    for sale in SaleRecord.objects.select_related("customer").iterator(chunk_size=500):
        customer = sale.customer
        name = customer.business_name or " ".join(
            part for part in (customer.first_name, customer.last_name) if part
        ).strip()
        SaleRecord.objects.filter(pk=sale.pk).update(
            customer_type_snapshot=customer.customer_type,
            customer_identification_type_snapshot=customer.identification_type,
            customer_identification_number_snapshot=customer.identification_number or "",
            customer_name_snapshot=name or "Cliente directo",
            customer_email_snapshot=customer.email or "",
            customer_phone_snapshot=customer.phone or "",
        )


class Migration(migrations.Migration):
    dependencies = [("sales", "0002_commercial_integrity_v110")]

    operations = [
        migrations.AlterField(
            model_name="salerecord",
            name="customer",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="sales",
                to="customers.customer",
            ),
        ),
        migrations.AddField(model_name="salerecord", name="customer_type_snapshot", field=models.CharField(blank=True, max_length=20)),
        migrations.AddField(model_name="salerecord", name="customer_identification_type_snapshot", field=models.CharField(blank=True, max_length=20)),
        migrations.AddField(model_name="salerecord", name="customer_identification_number_snapshot", field=models.CharField(blank=True, db_index=True, max_length=30)),
        migrations.AddField(model_name="salerecord", name="customer_name_snapshot", field=models.CharField(blank=True, db_index=True, max_length=240)),
        migrations.AddField(model_name="salerecord", name="customer_email_snapshot", field=models.EmailField(blank=True, max_length=254)),
        migrations.AddField(model_name="salerecord", name="customer_phone_snapshot", field=models.CharField(blank=True, max_length=30)),
        migrations.RunPython(backfill_customer_snapshots, migrations.RunPython.noop),
    ]
