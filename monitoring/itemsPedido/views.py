from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import ItemPedido
from pedidos.models import Pedido
from .services.productos_rpc import get_producto


@require_http_methods(["GET"])
def item_list(request):
    """GET: List all items"""
    try:
        items = ItemPedido.objects.all()
        items_data = []
        for item in items:
            producto_data = get_producto(item.producto_id) if item.producto_id else None
            item_dict = {
                'id': item.id,
                'pedido_id': item.pedido.id,
                'pedido_codigo': item.pedido.codigo,
                'producto_id': item.producto_id,
                'cantidad': item.cantidad,
                'precio_unitario': str(item.precio_unitario),
                'subtotal': str(item.subtotal),
            }
            if producto_data:
                item_dict['producto'] = {
                    'id': producto_data.get('id'),
                    'nombre': producto_data.get('nombre'),
                    'descripcion': producto_data.get('descripcion'),
                    'cantidad': producto_data.get('cantidad'),
                }
            items_data.append(item_dict)
        return JsonResponse({'items': items_data}, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def item_list_html(request):
    """HTML: List all items"""
    items = ItemPedido.objects.all().select_related('pedido')
    items_data = []
    for item in items:
        producto_data = get_producto(item.producto_id) if item.producto_id else None
        item_dict = {
            'id': item.id,
            'pedido_id': item.pedido.id,
            'pedido_codigo': item.pedido.codigo,
            'producto_id': item.producto_id,
            'cantidad': item.cantidad,
            'precio_unitario': str(item.precio_unitario),
            'subtotal': str(item.subtotal),
        }
        if producto_data:
            item_dict['producto'] = {
                'id': producto_data.get('id'),
                'nombre': producto_data.get('nombre'),
                'descripcion': producto_data.get('descripcion'),
                'cantidad': producto_data.get('cantidad'),
            }
        items_data.append(item_dict)
    
    return render(request, 'itemsPedido/list.html', {'items': items_data})


@require_http_methods(["GET"])
def item_list_by_pedido(request, pedido_id):
    """GET: List all items for a specific pedido"""
    try:
        pedido = Pedido.objects.get(id=pedido_id)
        items = ItemPedido.objects.filter(pedido=pedido)
        items_data = []
        for item in items:
            producto_data = get_producto(item.producto_id) if item.producto_id else None
            item_dict = {
                'id': item.id,
                'pedido_id': item.pedido.id,
                'pedido_codigo': item.pedido.codigo,
                'producto_id': item.producto_id,
                'cantidad': item.cantidad,
                'precio_unitario': str(item.precio_unitario),
                'subtotal': str(item.subtotal),
            }
            if producto_data:
                item_dict['producto'] = {
                    'id': producto_data.get('id'),
                    'nombre': producto_data.get('nombre'),
                    'descripcion': producto_data.get('descripcion'),
                    'cantidad': producto_data.get('cantidad'),
                }
            items_data.append(item_dict)
        return JsonResponse({'items': items_data}, status=200)
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def item_detail(request, item_id):
    """GET: Get a specific item by ID"""
    try:
        item = ItemPedido.objects.get(id=item_id)
        producto_data = get_producto(item.producto_id) if item.producto_id else None
        item_dict = {
            'id': item.id,
            'pedido_id': item.pedido.id,
            'pedido_codigo': item.pedido.codigo,
            'producto_id': item.producto_id,
            'cantidad': item.cantidad,
            'precio_unitario': str(item.precio_unitario),
            'subtotal': str(item.subtotal),
        }
        if producto_data:
            item_dict['producto'] = {
                'id': producto_data.get('id'),
                'nombre': producto_data.get('nombre'),
                'descripcion': producto_data.get('descripcion'),
                'cantidad': producto_data.get('cantidad'),
            }
        return JsonResponse(item_dict, status=200)
    except ItemPedido.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def item_create(request):
    """POST: Create a new item"""
    try:
        data = json.loads(request.body)
        pedido_id = data.get('pedido_id')
        producto_id = data.get('producto_id')
        
        if not pedido_id:
            return JsonResponse({'error': 'pedido_id is required'}, status=400)
        if not producto_id:
            return JsonResponse({'error': 'producto_id is required'}, status=400)
        
        # Verify producto exists via RPC
        producto_data = get_producto(producto_id)
        if not producto_data:
            return JsonResponse({'error': 'Producto not found'}, status=404)
        
        pedido = Pedido.objects.get(id=pedido_id)
        item = ItemPedido.objects.create(
            pedido=pedido,
            producto_id=producto_id,
            cantidad=data.get('cantidad', 1),
            precio_unitario=data.get('precio_unitario', 0)
        )
        item_dict = {
            'id': item.id,
            'pedido_id': item.pedido.id,
            'pedido_codigo': item.pedido.codigo,
            'producto_id': item.producto_id,
            'cantidad': item.cantidad,
            'precio_unitario': str(item.precio_unitario),
            'subtotal': str(item.subtotal),
        }
        if producto_data:
            item_dict['producto'] = {
                'id': producto_data.get('id'),
                'nombre': producto_data.get('nombre'),
                'descripcion': producto_data.get('descripcion'),
                'cantidad': producto_data.get('cantidad'),
            }
        return JsonResponse(item_dict, status=201)
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido not found'}, status=404)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["DELETE"])
def item_delete(request, item_id):
    """DELETE: Delete an item by ID"""
    try:
        item = ItemPedido.objects.get(id=item_id)
        item.delete()
        return JsonResponse({'message': 'Item deleted successfully'}, status=200)
    except ItemPedido.DoesNotExist:
        return JsonResponse({'error': 'Item not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
