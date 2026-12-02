
from django.urls import path

from .views import (
    DealerProfileView,
    DealerProfileCreateView,
    DealerListView,
    NearbyDealerListView,
    DealerProfileImageView,
)

urlpatterns = [
    path(
        'profile/create/',
        DealerProfileCreateView.as_view(),
        name='dealer-profile-create'
    ),

    path(
        'profile/',
        DealerProfileView.as_view(),
        name='dealer-profile'
    ),

    path(
        'profile/image/',
        DealerProfileImageView.as_view(),
        name='dealer-profile-image'
    ),

    path(
        'list/',
        DealerListView.as_view(),
        name='dealer-list'
    ),

    path(
        'nearby/',
        NearbyDealerListView.as_view(),
        name='nearby-dealer-list'
    ),
]
