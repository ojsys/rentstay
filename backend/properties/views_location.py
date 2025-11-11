from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
import requests
from django_filters.rest_framework import DjangoFilterBackend
from .models_location import State, LGA
from .serializers_location import StateSerializer, StateListSerializer, LGASerializer


class StateViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for Nigerian States

    list: Get all states (lightweight, without LGAs)
    retrieve: Get single state with all its LGAs
    lgas: Get LGAs for a specific state
    """
    queryset = State.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['geo_zone']
    search_fields = ['name', 'capital']
    ordering_fields = ['name', 'capital']
    ordering = ['name']
    pagination_class = None  # Disable pagination for states (only 37 items)

    def get_serializer_class(self):
        if self.action == 'list':
            return StateListSerializer
        return StateSerializer

    @action(detail=True, methods=['get'])
    def lgas(self, request, pk=None):
        """Get all LGAs for a specific state"""
        state = self.get_object()
        lgas = state.lgas.all()
        serializer = LGASerializer(lgas, many=True)
        return Response(serializer.data)


class LGAViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for Local Government Areas (LGAs)

    Filter by state: /api/lgas/?state=1
    Search by name: /api/lgas/?search=Jos
    """
    queryset = LGA.objects.select_related('state').all()
    serializer_class = LGASerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['state']
    search_fields = ['name']
    ordering_fields = ['name']
    ordering = ['name']


class ReverseGeocodeView(APIView):
    """Server-side proxy for reverse geocoding to avoid browser CORS issues"""

    def get(self, request):
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        if not lat or not lon:
            return Response({'detail': 'lat and lon are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            resp = requests.get(
                'https://nominatim.openstreetmap.org/reverse',
                params={'lat': lat, 'lon': lon, 'format': 'json'},
                headers={'User-Agent': 'RentStay-App'}
            )
            resp.raise_for_status()
            data = resp.json()
            address = data.get('address', {})
            simplified = {
                'city': address.get('city') or address.get('town') or address.get('state_district'),
                'state': address.get('state'),
                'display_name': data.get('display_name'),
                'raw': data,
            }
            return Response(simplified)
        except requests.RequestException as e:
            return Response({'detail': 'Geocoding failed', 'error': str(e)}, status=status.HTTP_502_BAD_GATEWAY)
