from django.db import migrations

CF_NAME = "flexoptix_serial"
CF_DEFAULTS = {
    "type": "text",
    "label": "Flexoptix Serial",
    "description": "Serial number used to enrich data from the Flexoptix API",
    "weight": 100,
}


def create_custom_fields(apps, schema_editor):
    CustomField = apps.get_model("extras", "CustomField")
    ContentType = apps.get_model("contenttypes", "ContentType")

    cable_ct, _ = ContentType.objects.get_or_create(app_label="dcim", model="cable")
    module_ct, _ = ContentType.objects.get_or_create(app_label="dcim", model="module")

    cf, _ = CustomField.objects.update_or_create(
        name=CF_NAME,
        defaults=CF_DEFAULTS,
    )
    cf.object_types.add(cable_ct, module_ct)


def remove_custom_fields(apps, schema_editor):
    CustomField = apps.get_model("extras", "CustomField")
    CustomField.objects.filter(name=CF_NAME).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("flexoptix_api", "0001_initial"),
        ("extras", "0134_owner"),
        ("dcim", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_custom_fields, remove_custom_fields),
    ]
