from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path('tabla/<int:pk>/', views.detalle, name='detalle'),
    path('estadisticas/', views.estadisticas, name='estadisticas'),
    path('nosotros/', views.nosotros, name='nosotros'),
    path('carrito/', views.ver_carrito, name='carrito'),
    path('carrito/agregar/<int:pk>/', views.agregar_al_carrito, name='carrito_agregar'),
    path('carrito/actualizar/<int:pk>/', views.actualizar_carrito, name='carrito_actualizar'),
    path('carrito/quitar/<int:pk>/', views.quitar_del_carrito, name='carrito_quitar'),
    path('carrito/vaciar/', views.vaciar_carrito, name='carrito_vaciar'),
]
