from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("invoices", "0004_alter_invoiceline_options_and_more"),
    ]

    operations = [
        migrations.AlterField(
            model_name="invoicerecord",
            name="customer_name",
            field=models.CharField(db_index=True, max_length=240),
        ),
    ]
