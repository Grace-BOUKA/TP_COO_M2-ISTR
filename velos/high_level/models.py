# Create your models here.
from django.db import models


class Pays(models.Model):
    nom = models.CharField(max_length=100)
    tva = models.FloatField()
    tarif_electrique = models.FloatField()
    salaire_minimum = models.FloatField()

    def __str__(self):
        return self.nom

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "tva": self.tva,
            "tarif_electrique": self.tarif_electrique,
            "salaire_minimum": self.salaire_minimum,
        }

    def json_extended(self):
        return self.json()


class Ville(models.Model):
    nom = models.CharField(max_length=100)
    taxe_immobiliere = models.FloatField()
    prix_m2 = models.FloatField()
    pays = models.ForeignKey(
        Pays,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return self.nom

    def costs(self):
        somme = 0
        for lieu in self.lieu_set.all():
            somme += lieu.costs()
        return somme

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "taxe_immobiliere": self.taxe_immobiliere,
            "prix_m2": self.prix_m2,
            "pays": self.pays_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "pays": self.pays.json_extended(),
        }


class Machine(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.FloatField()
    duree_de_vie = models.FloatField()
    cout_maintenance = models.FloatField()
    superficie = models.FloatField(default=0)
    # Ajout du lien vers Lieu pour que self.machine_set fonctionne dans Lieu
    lieu = models.ForeignKey(
        "Lieu",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.nom

    def costs(self):
        return self.prix

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix": self.prix,
            "duree_de_vie": self.duree_de_vie,
            "cout_maintenance": self.cout_maintenance,
            "superficie": self.superficie,
            "lieu": self.lieu_id,
        }

    def json_extended(self):
        # "lieu" reste un id : Lieu décrit déjà ses machines, on bouclerait sinon
        return self.json()


class QuantiteMachine(models.Model):
    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
    )
    nombre = models.FloatField()

    def __str__(self):
        return f"{self.machine.nom}: {self.nombre}"

    def json(self):
        return {
            "id": self.pk,
            "machine": self.machine_id,
            "nombre": self.nombre,
        }

    def json_extended(self):
        return {
            **self.json(),
            "machine": self.machine.json_extended(),
        }


class Lieu(models.Model):
    nom = models.CharField(max_length=100)
    ville = models.ForeignKey(
        Ville,
        on_delete=models.PROTECT,
    )
    superficie = models.FloatField()
    quantite_machines = models.ManyToManyField(QuantiteMachine, blank=True)
    consommation_electrique = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        cout_immo = self.superficie * self.ville.prix_m2
        cout_energie = self.consommation_electrique * self.ville.pays.tarif_electrique

        # Somme des machines rattachées
        cout_machines = 0
        for machine in self.machine_set.all():
            cout_machines += machine.costs()

        # Coût des stocks rattachés
        cout_stocks = 0
        for stock in self.stock_set.all():
            cout_stocks += stock.costs()

        return cout_immo + cout_energie + cout_machines + cout_stocks

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "ville": self.ville_id,
            "superficie": self.superficie,
            "quantite_machines": [qm.pk for qm in self.quantite_machines.all()],
            "consommation_electrique": self.consommation_electrique,
        }

    def json_extended(self):
        return {
            **self.json(),
            "ville": self.ville.json_extended(),
            "quantite_machines": [
                qm.json_extended() for qm in self.quantite_machines.all()
            ],
        }


class QuantiteProduit(models.Model):
    nombre = models.FloatField()
    produit = models.ForeignKey(
        "Produit",
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return f"{self.produit.nom}: {self.nombre}"

    def costs(self):
        # Correction de la syntaxe Python (pas d'accolades !)
        return self.nombre * self.produit.prix_de_vente

    def json(self):
        return {
            "id": self.pk,
            "nombre": self.nombre,
            "produit": self.produit_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "produit": self.produit.json_extended(),
        }


class Stock(models.Model):
    quantite_produits = models.ManyToManyField(QuantiteProduit)
    palettes_max = models.FloatField()
    lieu = models.ForeignKey(
        Lieu,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )

    def __str__(self):
        return f"quantité palettes: {self.palettes_max}"

    def costs(self):
        somme = 0
        # Correction : accès QuerySet ManyToMany avec .all()
        for qp in self.quantite_produits.all():
            somme += qp.costs()
        return somme

    def json(self):
        return {
            "id": self.pk,
            "quantite_produits": [qp.pk for qp in self.quantite_produits.all()],
            "palettes_max": self.palettes_max,
            "lieu": self.lieu_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "quantite_produits": [
                qp.json_extended() for qp in self.quantite_produits.all()
            ],
            "lieu": self.lieu.json_extended() if self.lieu else None,
        }


class Transport(models.Model):
    nombre_palettes = models.FloatField()
    cout = models.FloatField()
    delai = models.FloatField()
    depart = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
        related_name="+",
    )
    arrivee = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
        related_name="+",
    )

    def __str__(self):
        return f"Depart: {self.depart}; Arrivée: {self.arrivee}"

    def costs(self):
        return self.cout

    def json(self):
        return {
            "id": self.pk,
            "nombre_palettes": self.nombre_palettes,
            "cout": self.cout,
            "delai": self.delai,
            "depart": self.depart_id,
            "arrivee": self.arrivee_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "depart": self.depart.json_extended(),
            "arrivee": self.arrivee.json_extended(),
        }


class Operation(models.Model):
    nom = models.CharField(max_length=100)
    operation_suivante = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    cout = models.FloatField()
    machine = models.ForeignKey(
        Machine,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    quantite_produits = models.ManyToManyField(QuantiteProduit)
    heures_de_travail = models.FloatField(default=0)
    consommation_electrique = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        cout_machine = 0
        if self.machine:
            cout_machine = self.machine.costs()

        cout_mo = 0
        cout_energie = 0
        return cout_machine + cout_mo + cout_energie

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "operation_suivante": self.operation_suivante_id,
            "cout": self.cout,
            "machine": self.machine_id,
            "quantite_produits": [qp.pk for qp in self.quantite_produits.all()],
            "heures_de_travail": self.heures_de_travail,
            "consommation_electrique": self.consommation_electrique,
        }

    def json_extended(self):
        return {
            **self.json(),
            "operation_suivante": self.operation_suivante.json_extended()
            if self.operation_suivante
            else None,
            "machine": self.machine.json_extended() if self.machine else None,
            "quantite_produits": [
                qp.json_extended() for qp in self.quantite_produits.all()
            ],
        }


class Produit(models.Model):
    nom = models.CharField(max_length=100)
    prix_de_vente = models.FloatField()
    duree_de_vie = models.FloatField()
    nombre_par_palette = models.FloatField()
    # Première opération de fabrication (vide pour un produit acheté tel quel)
    operations = models.ForeignKey(
        Operation,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    def __str__(self):
        return self.nom

    def costs(self):
        return self.prix_de_vente

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_de_vente": self.prix_de_vente,
            "duree_de_vie": self.duree_de_vie,
            "nombre_par_palette": self.nombre_par_palette,
            "operations": self.operations_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "operations": self.operations.json_extended() if self.operations else None,
        }


class PrixProduit(models.Model):
    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
    )
    prix_achat = models.FloatField()

    def __str__(self):
        return self.produit.nom

    def costs(self):
        return self.prix_achat

    def json(self):
        return {
            "id": self.pk,
            "produit": self.produit_id,
            "prix_achat": self.prix_achat,
        }

    def json_extended(self):
        return {
            **self.json(),
            "produit": self.produit.json_extended(),
        }


class Fournisseur(models.Model):
    nom = models.CharField(max_length=100)
    prix_produits = models.ManyToManyField(PrixProduit)

    def __str__(self):
        return self.nom

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "prix_produits": [pp.pk for pp in self.prix_produits.all()],
        }

    def json_extended(self):
        return {
            **self.json(),
            "prix_produits": [pp.json_extended() for pp in self.prix_produits.all()],
        }


class PointDeVente(models.Model):
    nom = models.CharField(max_length=100)
    lieu = models.ForeignKey(
        Lieu,
        on_delete=models.PROTECT,
    )
    heures_de_travail = models.FloatField()
    stock = models.ForeignKey(
        Stock,
        on_delete=models.PROTECT,
    )

    def __str__(self):
        return self.nom

    def costs(self):
        cout_lieu = 0
        if self.lieu:
            cout_lieu = self.lieu.costs()

        cout_transports = 0
        # Transports qui livrent le lieu du point de vente
        for transport in Transport.objects.filter(arrivee=self.lieu):
            cout_transports += transport.costs()

        return cout_lieu + cout_transports

    def json(self):
        return {
            "id": self.pk,
            "nom": self.nom,
            "lieu": self.lieu_id,
            "heures_de_travail": self.heures_de_travail,
            "stock": self.stock_id,
        }

    def json_extended(self):
        return {
            **self.json(),
            "lieu": self.lieu.json_extended(),
            "stock": self.stock.json_extended(),
        }


class Facture(models.Model):
    quantite_produits = models.ManyToManyField(QuantiteProduit)
    reduction = models.FloatField()
    point_de_vente = models.ForeignKey(
        PointDeVente,
        on_delete=models.PROTECT,
    )
    client = models.CharField(max_length=100)

    def __str__(self):
        return f"Facture du client: {self.client}"

    def json(self):
        return {
            "id": self.pk,
            "quantite_produits": [qp.pk for qp in self.quantite_produits.all()],
            "reduction": self.reduction,
            "point_de_vente": self.point_de_vente_id,
            "client": self.client,
        }

    def json_extended(self):
        return {
            **self.json(),
            "quantite_produits": [
                qp.json_extended() for qp in self.quantite_produits.all()
            ],
            "point_de_vente": self.point_de_vente.json_extended(),
        }
