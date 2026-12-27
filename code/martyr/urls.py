from django.urls import path
from . import views

urlpatterns = [
    path('filters/', views.MartyrFiltersView.as_view(), name='martyr-filters'),
    path('<int:id>/', views.MartyrView.as_view(), name='martyr-detail'),
    path("specials/", views.SpecialMartyrsListView.as_view(), name="special-martyrs"),
    path('all/', views.MartyrListView.as_view(), name='martyr-list'),
    path('<int:martyr_id>/salavat/', views.MartyrSalavatAPIView.as_view(), name='martyr-salavat'),
]