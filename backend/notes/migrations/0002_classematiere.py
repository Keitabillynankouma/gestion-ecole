# Coefficients par classe (une matière peut avoir un coefficient différent selon la classe).

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('eleves', '0001_initial'),
        ('notes', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='ClasseMatiere',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('coefficient', models.PositiveSmallIntegerField(default=1, verbose_name='Coefficient')),
                ('classe', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='coefficients', to='eleves.classe')),
                ('matiere', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='coefficients_classe', to='notes.matiere')),
            ],
            options={
                'verbose_name': 'Coefficient par classe',
                'verbose_name_plural': 'Coefficients par classe',
                'unique_together': {('classe', 'matiere')},
            },
        ),
    ]
