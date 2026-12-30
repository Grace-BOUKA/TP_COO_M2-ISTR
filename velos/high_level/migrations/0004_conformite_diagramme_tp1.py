"""Remet les modèles en accord avec le diagramme du TP 1.

- Operation.Operation_suivante -> operation_suivante
- Produit.operations (supprimé par la migration 0003)
- Transport.arrivee : un Lieu, et non une Ville
"""

import django.db.models.deletion
from django.db import migrations, models


def reprendre_arrivees(apps, schema_editor):
    """Remplace chaque ville d'arrivée par un lieu de cette ville."""
    Lieu = apps.get_model("high_level", "Lieu")
    Transport = apps.get_model("high_level", "Transport")
    for transport in Transport.objects.all():
        ville = transport.arrivee
        lieu = Lieu.objects.filter(ville=ville).first()
        if lieu is None:
            lieu = Lieu.objects.create(
                nom=f"Dépôt {ville.nom}",
                ville=ville,
                superficie=0,
                consommation_electrique=0,
            )
        transport.arrivee_lieu = lieu
        transport.save()


class Migration(migrations.Migration):

    dependencies = [
        (
            "high_level",
            "0003_remove_machine_superfice_remove_produit_operations_and_more",
        ),
    ]

    operations = [
        migrations.RenameField(
            model_name="operation",
            old_name="Operation_suivante",
            new_name="operation_suivante",
        ),
        migrations.AddField(
            model_name="produit",
            name="operations",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                to="high_level.operation",
            ),
        ),
        migrations.AlterField(
            model_name="transport",
            name="depart",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="high_level.lieu",
            ),
        ),
        migrations.AddField(
            model_name="transport",
            name="arrivee_lieu",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="high_level.lieu",
            ),
        ),
        migrations.RunPython(reprendre_arrivees),
        migrations.RemoveField(
            model_name="transport",
            name="arrivee",
        ),
        migrations.RenameField(
            model_name="transport",
            old_name="arrivee_lieu",
            new_name="arrivee",
        ),
        migrations.AlterField(
            model_name="transport",
            name="arrivee",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="+",
                to="high_level.lieu",
            ),
        ),
    ]
