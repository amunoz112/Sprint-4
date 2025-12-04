from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
from .models import Pedido
from itemsPedido.models import ItemPedido
from itemsPedido.services.productos_rpc import get_producto


@require_http_methods(["GET"])
def pedido_list(request):
    """GET: List all pedidos"""
    try:
        pedidos = Pedido.objects.all()
        pedidos_data = []
        for pedido in pedidos:
            pedidos_data.append({
                'id': pedido.id,
                'codigo': pedido.codigo,
                'fecha_creacion': pedido.fecha_creacion.isoformat(),
                'monto_total': str(pedido.monto_total),
                'estado': pedido.estado,
            })
        return JsonResponse({'pedidos': pedidos_data}, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def pedido_list_html(request):
    """HTML: List all pedidos"""
    pedidos = Pedido.objects.all().order_by('-fecha_creacion')
    return render(request, 'pedidos/list.html', {'pedidos': pedidos})


@require_http_methods(["GET"])
def pedido_detail(request, pedido_id):
    """GET: Get a specific pedido by ID with items and stock validation"""
    try:
        pedido = Pedido.objects.get(id=pedido_id)
        items = ItemPedido.objects.filter(pedido=pedido)
        
        # Build items list with stock validation
        items_data = []
        stock_issues = []
        
        for item in items:
            producto_data = get_producto(item.producto_id) if item.producto_id else None
            
            item_dict = {
                'id': item.id,
                'producto_id': item.producto_id,
                'cantidad_requerida': item.cantidad,
                'precio_unitario': str(item.precio_unitario),
                'subtotal': str(item.subtotal),
            }
            
            # Add producto information and check stock
            if producto_data:
                producto_stock = producto_data.get('cantidad', 0)
                cantidad_requerida = item.cantidad
                item_dict['producto'] = {
                    'id': producto_data.get('id'),
                    'nombre': producto_data.get('nombre'),
                    'descripcion': producto_data.get('descripcion'),
                    'cantidad_en_stock': producto_stock,
                }
                
                # Check if there's enough stock
                if producto_stock < cantidad_requerida:
                    stock_issues.append({
                        'producto_id': producto_data.get('id'),
                        'producto_nombre': producto_data.get('nombre'),
                        'cantidad_requerida': cantidad_requerida,
                        'cantidad_disponible': producto_stock,
                        'faltante': cantidad_requerida - producto_stock,
                    })
                    item_dict['stock_suficiente'] = False
                else:
                    item_dict['stock_suficiente'] = True
            else:
                item_dict['producto'] = None
                item_dict['stock_suficiente'] = None
                stock_issues.append({
                    'producto_id': item.producto_id,
                    'error': 'Producto no encontrado en el servicio de productos'
                })
            
            items_data.append(item_dict)
        
        # Build response
        response_data = {
            'id': pedido.id,
            'codigo': pedido.codigo,
            'fecha_creacion': pedido.fecha_creacion.isoformat(),
            'monto_total': str(pedido.monto_total),
            'estado': pedido.estado,
            'items': items_data,
            'total_items': len(items_data),
            'stock_validation': {
                'todos_los_items_tienen_stock': len(stock_issues) == 0,
                'problemas_stock': stock_issues,
                'cantidad_problemas': len(stock_issues),
            }
        }
        
        return JsonResponse(response_data, status=200)
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def pedido_detail_html(request, pedido_id):
    """HTML: Get a specific pedido by ID with items and stock validation"""
    pedido = get_object_or_404(Pedido, id=pedido_id)
    items = ItemPedido.objects.filter(pedido=pedido)
    
    # Build items list with stock validation
    items_data = []
    stock_issues = []
    
    for item in items:
        producto_data = get_producto(item.producto_id) if item.producto_id else None
        
        item_dict = {
            'id': item.id,
            'producto_id': item.producto_id,
            'cantidad_requerida': item.cantidad,
            'precio_unitario': str(item.precio_unitario),
            'subtotal': str(item.subtotal),
        }
        
        # Add producto information and check stock
        if producto_data:
            producto_stock = producto_data.get('cantidad', 0)
            cantidad_requerida = item.cantidad
            item_dict['producto'] = {
                'id': producto_data.get('id'),
                'nombre': producto_data.get('nombre'),
                'descripcion': producto_data.get('descripcion'),
                'cantidad_en_stock': producto_stock,
            }
            
            # Check if there's enough stock
            if producto_stock < cantidad_requerida:
                stock_issues.append({
                    'producto_id': producto_data.get('id'),
                    'producto_nombre': producto_data.get('nombre'),
                    'cantidad_requerida': cantidad_requerida,
                    'cantidad_disponible': producto_stock,
                    'faltante': cantidad_requerida - producto_stock,
                })
                item_dict['stock_suficiente'] = False
            else:
                item_dict['stock_suficiente'] = True
        else:
            item_dict['producto'] = None
            item_dict['stock_suficiente'] = None
            stock_issues.append({
                'producto_id': item.producto_id,
                'error': 'Producto no encontrado en el servicio de productos'
            })
        
        items_data.append(item_dict)
    
    context = {
        'pedido': pedido,
        'items': items_data,
        'total_items': len(items_data),
        'stock_validation': {
            'todos_los_items_tienen_stock': len(stock_issues) == 0,
            'problemas_stock': stock_issues,
            'cantidad_problemas': len(stock_issues),
        }
    }
    
    return render(request, 'pedidos/detail.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def pedido_create(request):
    """POST: Create a new pedido"""
    try:
        data = json.loads(request.body)
        pedido = Pedido.objects.create(
            codigo=data.get('codigo'),
            monto_total=data.get('monto_total', 0),
            estado=data.get('estado', 'PEND')
        )
        return JsonResponse({
            'id': pedido.id,
            'codigo': pedido.codigo,
            'fecha_creacion': pedido.fecha_creacion.isoformat(),
            'monto_total': str(pedido.monto_total),
            'estado': pedido.estado,
        }, status=201)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
@require_http_methods(["DELETE"])
def pedido_delete(request, pedido_id):
    """DELETE: Delete a pedido by ID"""
    try:
        pedido = Pedido.objects.get(id=pedido_id)
        pedido.delete()
        return JsonResponse({'message': 'Pedido deleted successfully'}, status=200)
    except Pedido.DoesNotExist:
        return JsonResponse({'error': 'Pedido not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
