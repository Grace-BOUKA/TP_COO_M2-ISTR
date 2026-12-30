# Create your tests here.
from django.test import TestCase

from .models import (
    Facture,
    Fournisseur,
    Lieu,
    Machine,
    Operation,
    Pays,
    PointDeVente,
    PrixProduit,
    Produit,
    QuantiteMachine,
    QuantiteProduit,
    Stock,
    Transport,
    Ville,
)


class MachineModelTests(TestCase):
    def test_machine_creation(self):
        self.assertEqual(Machine.objects.count(), 0)
        Machine.objects.create(
            nom="CNC",
            prix=28000,
            duree_de_vie=5,
            cout_maintenance=5000,
            superficie=20,
        )
        self.assertEqual(Machine.objects.count(), 1)


class TestUnitaireCosts(TestCase):
    def test_unitaire(self):
        pays = Pays.objects.create(
            nom="France",
            tva=20,
            tarif_electrique=0.2,
            salaire_minimum=12,
        )

        ville = Ville.objects.create(
            nom="Labège",
            taxe_immobiliere=1000,
            prix_m2=2000,
            pays=pays,
        )

        lieu = Lieu.objects.create(
            nom="Entrepot de Labège",
            superficie=50,
            consommation_electrique=5000,
            ville=ville,
        )

        Machine.objects.create(
            nom="Machine 1",
            prix=10000,
            duree_de_vie=5,
            cout_maintenance=100,
            superficie=10,
            lieu=lieu,
        )
        Machine.objects.create(
            nom="Machine 2",
            prix=5000,
            duree_de_vie=5,
            cout_maintenance=100,
            superficie=10,
            lieu=lieu,
        )

        tubes = Produit.objects.create(
            nom="Tubes d'acier",
            prix_de_vente=1000,
            duree_de_vie=10,
            nombre_par_palette=100,
        )
        cables = Produit.objects.create(
            nom="Câbles",
            prix_de_vente=3000,
            duree_de_vie=10,
            nombre_par_palette=100,
        )

        qp1 = QuantiteProduit.objects.create(produit=tubes, nombre=2)
        qp2 = QuantiteProduit.objects.create(produit=cables, nombre=1)

        stock = Stock.objects.create(palettes_max=10, lieu=lieu)
        stock.quantite_produits.add(qp1, qp2)

        lieu_teste = Lieu.objects.first()
        self.assertEqual(lieu_teste.costs(), 121000)

        # if(self.assertEqual(lieu_teste.costs(), 111000)=="OK"):
        #     print(f"SUCCES! | Valeur retournée: [{lieu_teste}] | Valeur attendue: 111000")

        # else:
        #     print(f"ECHEC! | Valeur retournée: {lieu_teste}")


class JsonTests(TestCase):
    def setUp(self):
        self.pays = Pays.objects.create(
            nom="France", tva=20, tarif_electrique=0.2, salaire_minimum=12
        )
        self.ville = Ville.objects.create(
            nom="Labège", taxe_immobiliere=1000, prix_m2=2000, pays=self.pays
        )
        self.machine = Machine.objects.create(
            nom="CNC", prix=28000, duree_de_vie=5, cout_maintenance=5000, superficie=20
        )
        self.qm = QuantiteMachine.objects.create(machine=self.machine, nombre=2)
        self.lieu = Lieu.objects.create(
            nom="Entrepôt",
            ville=self.ville,
            superficie=50,
            consommation_electrique=5000,
        )
        self.lieu.quantite_machines.add(self.qm)
        self.tube = Produit.objects.create(
            nom="Tube", prix_de_vente=10, duree_de_vie=10, nombre_par_palette=100
        )
        self.qp_tube = QuantiteProduit.objects.create(produit=self.tube, nombre=6)
        self.operation = Operation.objects.create(
            nom="Soudure", cout=30, machine=self.machine, consommation_electrique=5
        )
        self.operation.quantite_produits.add(self.qp_tube)
        self.velo = Produit.objects.create(
            nom="Vélo",
            prix_de_vente=500,
            duree_de_vie=10,
            nombre_par_palette=4,
            operations=self.operation,
        )
        self.qp_velo = QuantiteProduit.objects.create(produit=self.velo, nombre=3)
        self.prix = PrixProduit.objects.create(produit=self.tube, prix_achat=4)
        self.fournisseur = Fournisseur.objects.create(nom="Acier SA")
        self.fournisseur.prix_produits.add(self.prix)
        self.stock = Stock.objects.create(palettes_max=10, lieu=self.lieu)
        self.stock.quantite_produits.add(self.qp_velo)
        self.pdv = PointDeVente.objects.create(
            nom="Magasin", lieu=self.lieu, heures_de_travail=35, stock=self.stock
        )
        self.transport = Transport.objects.create(
            nombre_palettes=2, cout=100, delai=3, depart=self.lieu, arrivee=self.lieu
        )
        self.facture = Facture.objects.create(
            reduction=0, point_de_vente=self.pdv, client="Alice"
        )
        self.facture.quantite_produits.add(self.qp_velo)

    def test_detail_views(self):
        """Chaque route renvoie tous les champs de l'objet demandé."""
        routes = {
            "pays": self.pays,
            "ville": self.ville,
            "machine": self.machine,
            "quantite-machine": self.qm,
            "lieu": self.lieu,
            "quantite-produit": self.qp_velo,
            "stock": self.stock,
            "transport": self.transport,
            "operation": self.operation,
            "produit": self.velo,
            "prix-produit": self.prix,
            "fournisseur": self.fournisseur,
            "point-de-vente": self.pdv,
            "facture": self.facture,
        }
        for route, objet in routes.items():
            with self.subTest(route=route):
                response = self.client.get(f"/{route}/{objet.pk}")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json(), objet.json())
                meta = objet._meta
                champs = {f.name for f in (*meta.fields, *meta.many_to_many)}
                self.assertEqual(set(response.json()), champs)

    def test_json_relations(self):
        self.assertEqual(self.ville.json()["pays"], self.pays.pk)
        self.assertEqual(self.lieu.json()["quantite_machines"], [self.qm.pk])
        self.assertIsNone(self.tube.json()["operations"])

    def test_404(self):
        self.assertEqual(self.client.get("/ville/999").status_code, 404)

    def test_api(self):
        response = self.client.get(f"/api/{self.pdv.pk}")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["lieu"]["ville"]["pays"]["nom"], "France")
        self.assertEqual(data["lieu"]["quantite_machines"][0]["machine"]["nom"], "CNC")
        velo = data["stock"]["quantite_produits"][0]["produit"]
        self.assertEqual(velo["operations"]["machine"]["prix"], 28000)
        tube = velo["operations"]["quantite_produits"][0]["produit"]
        self.assertEqual(tube["nom"], "Tube")

    def test_json_extended(self):
        for objet in (self.transport, self.fournisseur, self.facture):
            with self.subTest(objet=objet):
                self.assertEqual(set(objet.json_extended()), set(objet.json()))
        self.assertEqual(self.transport.json_extended()["arrivee"]["nom"], "Entrepôt")

    def test_point_de_vente_costs(self):
        # 50 * 2000 + 5000 * 0.2 + stock 3 * 500 + transport 100
        self.assertEqual(self.pdv.costs(), 102600)
