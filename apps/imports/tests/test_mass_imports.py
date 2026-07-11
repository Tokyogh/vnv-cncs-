from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.conf import settings
from django.urls import reverse

from apps.branches.models import Branch
from apps.companies.models import Company
from apps.customers.models import Customer
from apps.imports.models import ImportBatch
from apps.inventory.models import BranchStock, InventoryItem
from apps.vehicles.models import Vehicle, VehiclePartSpecification


class MassiveImportsTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_superuser(username="admin", email="admin@example.com", password="pass12345")
        self.company = Company.objects.create(legal_name="Vinova Ecuador S.A.", commercial_name="Vinova", ruc="0999999999001")
        self.branch = Branch.objects.create(company=self.company, name="Quito Norte", code="quito-norte", city="Quito")

    def upload_csv(self, import_type, content, **extra):
        uploaded = SimpleUploadedFile("import.csv", content.encode("utf-8"), content_type="text/csv")
        self.client.force_login(self.user)
        payload = {"import_type": import_type, "original_file": uploaded, "notes": "test"}
        payload.update(extra)
        return self.client.post(reverse("imports_internal:create"), payload)

    def test_vehicle_import_preview_and_confirm(self):
        csv_data = "marca,modelo,año,vin,placa,precio,estado,sucursal_codigo,publicar_en_catalogo,destacado,motor,garantia\nChevrolet,Camaro,2024,VINIMPORT001,ABC123,65000,Disponible,quito-norte,si,si,V8 6.2L,3 años\n"
        response = self.upload_csv(ImportBatch.ImportType.VEHICLES, csv_data)
        self.assertEqual(response.status_code, 302)
        batch = ImportBatch.objects.get()
        self.assertEqual(batch.status, ImportBatch.Status.VALIDATED)
        self.assertEqual(batch.valid_rows, 1)
        self.client.post(reverse("imports_internal:confirm", kwargs={"pk": batch.pk}))
        vehicle = Vehicle.objects.get(vin="VINIMPORT001")
        self.assertEqual(vehicle.branch, self.branch)
        self.assertTrue(vehicle.is_featured)
        self.assertTrue(VehiclePartSpecification.objects.filter(vehicle=vehicle, part_code=VehiclePartSpecification.PartCode.ENGINE).exists())
        batch.refresh_from_db()
        self.assertEqual(batch.created_count, 1)
        self.assertEqual(batch.status, ImportBatch.Status.COMPLETED)

    def test_customer_import_does_not_require_branch(self):
        csv_data = "tipo,identificacion_tipo,identificacion,nombres,apellidos,email,ciudad,provincia\nnatural,cedula,0102030405,Pepe,Mora,pepe@example.com,Guayaquil,Guayas\n"
        response = self.upload_csv(ImportBatch.ImportType.CUSTOMERS, csv_data)
        self.assertEqual(response.status_code, 302)
        batch = ImportBatch.objects.get()
        self.assertEqual(batch.valid_rows, 1)
        self.client.post(reverse("imports_internal:confirm", kwargs={"pk": batch.pk}))
        customer = Customer.objects.get(identification_number="0102030405")
        self.assertEqual(customer.city, "Guayaquil")
        self.assertIsNone(customer.assigned_branch)

    def test_inventory_and_stock_import(self):
        item_csv = "sku,nombre,categoria,tipo_articulo,precio,costo,publico,controla_stock\nACEITE-5W30,Aceite 5W30,Aceites,aceite,12.50,8.00,si,si\n"
        self.upload_csv(ImportBatch.ImportType.INVENTORY, item_csv)
        item_batch = ImportBatch.objects.get(import_type=ImportBatch.ImportType.INVENTORY)
        self.client.post(reverse("imports_internal:confirm", kwargs={"pk": item_batch.pk}))
        self.assertTrue(InventoryItem.objects.filter(sku="ACEITE-5W30").exists())

        stock_csv = "sku,sucursal_codigo,cantidad,stock_minimo,ubicacion\nACEITE-5W30,quito-norte,50,10,Bodega A\n"
        self.upload_csv(ImportBatch.ImportType.STOCK, stock_csv)
        stock_batch = ImportBatch.objects.get(import_type=ImportBatch.ImportType.STOCK)
        self.client.post(reverse("imports_internal:confirm", kwargs={"pk": stock_batch.pk}))
        stock = BranchStock.objects.get(item__sku="ACEITE-5W30", branch=self.branch)
        self.assertEqual(str(stock.quantity), "50.00")
        self.assertEqual(str(stock.minimum_stock), "10.00")

    def test_vehicle_import_can_use_default_branch(self):
        csv_data = "marca,modelo,año,vin,precio,estado\nChevrolet,Tracker,2025,VINIMPORTDEFAULT,29000,Disponible\n"
        response = self.upload_csv(ImportBatch.ImportType.VEHICLES, csv_data, default_branch=str(self.branch.pk), require_vehicle_branch="on")
        self.assertEqual(response.status_code, 302)
        batch = ImportBatch.objects.get(original_filename="import.csv")
        self.assertEqual(batch.default_branch, self.branch)
        self.assertEqual(batch.valid_rows, 1)
        self.client.post(reverse("imports_internal:confirm", kwargs={"pk": batch.pk}))
        self.assertEqual(Vehicle.objects.get(vin="VINIMPORTDEFAULT").branch, self.branch)

    def test_import_original_file_uses_private_storage(self):
        csv_data = "marca,modelo,año,vin,precio,estado\nChevrolet,Spark,2023,VINPRIVATE001,12000,Disponible\n"
        self.upload_csv(ImportBatch.ImportType.VEHICLES, csv_data)
        batch = ImportBatch.objects.get()
        self.assertIn(str(settings.PRIVATE_STORAGE_ROOT), str(batch.original_file.storage.location))
        self.assertTrue(batch.original_file.name.startswith("imports/originals/"))

    def test_imports_home_and_template_are_protected(self):
        response = self.client.get(reverse("imports_internal:home"))
        self.assertEqual(response.status_code, 302)
        self.client.force_login(self.user)
        response = self.client.get(reverse("imports_internal:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Importaciones masivas")
        template = self.client.get(reverse("imports_internal:template", kwargs={"import_type": "vehicles"}))
        self.assertEqual(template.status_code, 200)
        self.assertIn("text/csv", template["Content-Type"])
        self.assertContains(template, "publicar_en_catalogo")
        xlsx_template = self.client.get(reverse("imports_internal:template", kwargs={"import_type": "vehicles"}) + "?format=xlsx")
        self.assertEqual(xlsx_template.status_code, 200)
        self.assertIn("spreadsheetml", xlsx_template["Content-Type"])
