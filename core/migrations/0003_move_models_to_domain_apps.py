from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_alter_cartitem_cart'),
        ('customer', '0001_initial'),
        ('product', '0001_initial'),
        ('order', '0001_initial'),
        ('cart', '0001_initial'),
        ('stock', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(
                    name='CartItem',
                ),
                migrations.DeleteModel(
                    name='Cart',
                ),
                migrations.DeleteModel(
                    name='OrderItem',
                ),
                migrations.DeleteModel(
                    name='Order',
                ),
                migrations.DeleteModel(
                    name='Stock',
                ),
                migrations.DeleteModel(
                    name='Product',
                ),
                migrations.DeleteModel(
                    name='Customer',
                ),
            ],
            database_operations=[],
        ),
    ]
