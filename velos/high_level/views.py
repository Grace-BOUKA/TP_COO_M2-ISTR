from django.http import JsonResponse
from django.views.generic import DetailView

from . import models


class JsonDetailView(DetailView):
    """DetailView qui répond en JSON au lieu d'utiliser un template HTML."""

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(self.object.json(), **response_kwargs)


class PaysDetailView(JsonDetailView):
    model = models.Pays


class VilleDetailView(JsonDetailView):
    model = models.Ville


class MachineDetailView(JsonDetailView):
    model = models.Machine


class QuantiteMachineDetailView(JsonDetailView):
    model = models.QuantiteMachine


class LieuDetailView(JsonDetailView):
    model = models.Lieu


class QuantiteProduitDetailView(JsonDetailView):
    model = models.QuantiteProduit


class StockDetailView(JsonDetailView):
    model = models.Stock


class TransportDetailView(JsonDetailView):
    model = models.Transport


class OperationDetailView(JsonDetailView):
    model = models.Operation


class ProduitDetailView(JsonDetailView):
    model = models.Produit


class PrixProduitDetailView(JsonDetailView):
    model = models.PrixProduit


class FournisseurDetailView(JsonDetailView):
    model = models.Fournisseur


class PointDeVenteDetailView(JsonDetailView):
    model = models.PointDeVente


class FactureDetailView(JsonDetailView):
    model = models.Facture


class ApiView(DetailView):
    """Un point de vente et toutes ses relations, pour le code C++."""

    model = models.PointDeVente

    def render_to_response(self, context, **response_kwargs):
        return JsonResponse(self.object.json_extended(), **response_kwargs)
