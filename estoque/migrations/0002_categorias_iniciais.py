from django.db import migrations

CATEGORIAS = [
    'Grãos e cereais', 'Laticínios', 'Carnes e ovos', 'Hortifrúti', 'Enlatados e conservas',
    'Massas e farináceos', 'Bebidas', 'Doces e sobremesas', 'Temperos e condimentos',
    'Congelados', 'Padaria', 'Limpeza e higiene', 'Outros',
]


def criar_categorias(apps, schema_editor):
    Category = apps.get_model('estoque', 'Category')
    for nome in CATEGORIAS:
        Category.objects.get_or_create(name=nome)


class Migration(migrations.Migration):
    dependencies = [('estoque', '0001_initial')]
    operations = [migrations.RunPython(criar_categorias, migrations.RunPython.noop)]
