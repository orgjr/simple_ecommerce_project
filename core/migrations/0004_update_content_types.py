from django.db import migrations

MODEL_APP_MAP = {
    'customer': 'customer',
    'product': 'product',
    'order': 'order',
    'orderitem': 'order',
    'cart': 'cart',
    'cartitem': 'cart',
    'stock': 'stock',
}


def forwards(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    for model, app_label in MODEL_APP_MAP.items():
        ContentType.objects.filter(app_label='core', model=model).update(
            app_label=app_label
        )


def backwards(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    for model, app_label in MODEL_APP_MAP.items():
        ContentType.objects.filter(app_label=app_label, model=model).update(
            app_label='core'
        )


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_move_models_to_domain_apps'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
