# Guía de Despliegue - Microservicios Productos y Monitoring

## 📋 Prerequisitos

1. **Terraform instalado** (versión >= 0.12)
   ```bash
   # Verificar instalación
   terraform version
   ```

2. **Credenciales configuradas para Terraform**
   - Tener un proyecto creado
   - Tener las credenciales configuradas para Terraform (archivo de credenciales o Application Default Credentials)

---

## 🚀 Paso 1: Configurar Terraform

### 1.1 Crear archivo de variables

Crea un archivo `terraform.tfvars` en el directorio raíz:

```hcl
project_id = "tu-proyecto-id"
```

**⚠️ IMPORTANTE**: Reemplaza `"tu-proyecto-id"` con tu Project ID real.

### 1.2 Verificar configuración

```bash
# Inicializar Terraform
terraform init

# Ver el plan de ejecución (sin aplicar)
terraform plan
```

---

## 🏗️ Paso 2: Desplegar Infraestructura

### 2.1 Aplicar configuración de Terraform

```bash
terraform apply
```

Cuando te pregunte, escribe `yes` para confirmar.

**⏱️ Tiempo estimado**: 5-10 minutos

### 2.2 Verificar recursos creados

```bash
# Ver las IPs públicas asignadas (si están configuradas como outputs)
terraform output
```

**Anota las siguientes IPs** (las necesitarás después):
- **Kong**: IP pública de `msd-kong-instance` (puedes obtenerla desde la consola o terraform output)
- **Productos**: IP pública de `msd-productos-ms` (10.128.0.84 interna)
- **Monitoring**: IP pública de `msd-monitoring-ms` (10.128.0.85 interna)

---

## 🗄️ Paso 3: Verificar Bases de Datos

Las bases de datos se inician automáticamente. Puedes verificar que estén corriendo conectándote vía SSH a las instancias usando tu método preferido de conexión.

**IPs internas de las bases de datos:**
- **PostgreSQL (productos-db)**: 10.128.0.82
- **MongoDB (monitoring-db)**: 10.128.0.86

**Para verificar:**
1. Conéctate vía SSH a cada instancia de base de datos
2. Ejecuta: `docker ps | grep productos-db` o `docker ps | grep monitoring-db`
3. Si los contenedores están corriendo, continúa al siguiente paso

---

## 🔧 Paso 4: Configurar Kong API Gateway

### 4.1 Conectarse a la instancia de Kong

Conéctate vía SSH a la instancia `msd-kong-instance` usando tu método preferido

### 4.2 Editar kong.yaml

```bash
cd /home/labs/ISIS2503-Microservices-AppDjango
sudo nano kong.yaml
```

### 4.3 Reemplazar placeholders

Busca estas líneas y reemplaza los placeholders con las IPs internas:

```yaml
upstreams:
  - name: productos_upstream
    targets:
      - target: 10.128.0.84:8080  # IP interna de productos-ms
        weight: 100

  - name: pedidos_upstream
    targets:
      - target: 10.128.0.85:8080  # IP interna de monitoring-ms
        weight: 100

  - name: items_upstream
    targets:
      - target: 10.128.0.85:8080  # IP interna de monitoring-ms (mismo que pedidos)
        weight: 100
```

**💾 Guarda el archivo** (Ctrl+O, Enter, Ctrl+X en nano)

### 4.4 Reiniciar Kong

```bash
docker restart kong
```

### 4.5 Verificar que Kong esté corriendo

```bash
docker ps | grep kong
docker logs kong --tail 20
```

**✅ Si ves que Kong está corriendo sin errores, continúa.**

---

## 🚀 Paso 5: Ejecutar Servicio de Productos

### 5.1 Conectarse a productos-ms

Conéctate vía SSH a la instancia `msd-productos-ms` usando tu método preferido

### 5.2 Navegar al directorio

```bash
cd /home/labs/ISIS2503-Microservices-AppDjango/productos
```

### 5.3 Construir imagen Docker

```bash
docker build -t productos-i .
```

### 5.4 Ejecutar contenedor

```bash
docker run -d --name productos-conta --restart=always \
  -p 8080:8080 \
  -e PRODUCTOS_DB_HOST=10.128.0.82 \
  -e PRODUCTOS_DB_PORT=5432 \
  -e PRODUCTOS_DB=productos_db \
  -e PRODUCTOS_DB_USER=productos_user \
  -e PRODUCTOS_DB_PASSWD=isis2503 \
  productos-i
```

### 5.5 Verificar que esté corriendo

```bash
docker ps | grep productos-conta
docker logs productos-conta --tail 20
```

**✅ Si ves que el servicio está corriendo, continúa.**

---

## 🚀 Paso 6: Ejecutar Servicio de Monitoring

### 6.1 Conectarse a monitoring-ms

Conéctate vía SSH a la instancia `msd-monitoring-ms` usando tu método preferido

### 6.2 Navegar al directorio

```bash
cd /home/labs/ISIS2503-Microservices-AppDjango/monitoring
```

### 6.3 Instalar dependencias (si no se instalaron automáticamente)

```bash
sudo pip3 install -r requirements.txt
```

### 6.4 Crear migraciones

```bash
sudo python3 manage.py makemigrations
```

### 6.5 Aplicar migraciones

```bash
sudo python3 manage.py migrate
```

### 6.6 Configurar variables de entorno

```bash
export MONGODB_HOST=10.128.0.86
export MONGODB_PORT=27017
export MONGODB_DB=pedidos_db
export MONGODB_USER=monitoring_user
export MONGODB_PASSWORD=isis2503
export PRODUCTOS_HOST=10.128.0.84
export PRODUCTOS_PORT=8080
```

### 6.7 Ejecutar servidor

```bash
sudo python3 manage.py runserver 0.0.0.0:8080
```

**💡 Nota**: Este comando se ejecuta en primer plano. Para ejecutarlo en segundo plano, usa:

```bash
sudo nohup python3 manage.py runserver 0.0.0.0:8080 > /tmp/monitoring.log 2>&1 &
```

**✅ Si el servidor inicia sin errores, continúa.**

---

## ✅ Paso 7: Verificar que Todo Funcione

### 7.1 Verificar Productos (directo)

```bash
# Desde tu máquina local o desde cualquier VM
curl http://<IP_PUBLICA_PRODUCTOS>:8080/api/productos/
```

### 7.2 Verificar Monitoring (directo)

```bash
curl http://<IP_PUBLICA_MONITORING>:8080/pedidos/
```

### 7.3 Verificar a través de Kong

```bash
# Productos vía Kong
curl http://<IP_PUBLICA_KONG>:8000/api/productos/

# Monitoring vía Kong
curl http://<IP_PUBLICA_KONG>:8000/pedidos/
```

**✅ Si todas las peticiones responden correctamente, ¡todo está funcionando!**

---

## 🔍 Paso 8: Verificación Adicional

### 8.1 Ver logs de servicios

**Productos:**
```bash
# Conéctate vía SSH a msd-productos-ms
docker logs productos-conta --tail 50
```

**Monitoring:**
```bash
# Conéctate vía SSH a msd-monitoring-ms
tail -f /tmp/monitoring.log  # Si usaste nohup
# O ver los logs directamente si está en primer plano
```

**Kong:**
```bash
# Conéctate vía SSH a msd-kong-instance
docker logs kong --tail 50
```

### 8.2 Verificar conectividad entre servicios

**Desde monitoring-ms, verificar conexión a productos:**
```bash
# Conéctate vía SSH a msd-monitoring-ms
curl http://10.128.0.84:8080/api/productos/
```

**Desde productos-ms, verificar conexión a base de datos:**
```bash
# Conéctate vía SSH a msd-productos-ms
docker exec productos-conta python -c "import os; print(os.getenv('PRODUCTOS_DB_HOST'))"
```

---

## 🛠️ Solución de Problemas Comunes

### Problema: Kong no puede conectarse a los servicios

**Solución:**
1. Verifica que los servicios estén corriendo: `docker ps` o `ps aux | grep python`
2. Verifica las IPs en `kong.yaml` sean las correctas (IPs internas, no públicas)
3. Verifica los firewalls desde la consola o terraform

### Problema: Monitoring no puede conectarse a MongoDB

**Solución:**
1. Verifica que MongoDB esté corriendo: `docker ps | grep monitoring-db`
2. Verifica las variables de entorno: `echo $MONGODB_HOST`
3. Prueba conexión directa: `docker exec -it monitoring-db mongosh -u monitoring_user -p isis2503`

### Problema: Productos no puede conectarse a PostgreSQL

**Solución:**
1. Verifica que PostgreSQL esté corriendo: `docker ps | grep productos-db`
2. Verifica las variables de entorno en el contenedor
3. Prueba conexión: `docker exec productos-db psql -U productos_user -d productos_db`

### Problema: Servicios no responden

**Solución:**
1. Verifica que los puertos estén abiertos: `netstat -tulpn | grep 8080`
2. Verifica los logs de los servicios
3. Verifica los firewalls

---

## 📝 Resumen de IPs Importantes

| Servicio | IP Interna | IP Pública | Puerto |
|----------|------------|------------|--------|
| Kong | 10.128.0.81 | (verificar) | 8000 |
| Productos DB | 10.128.0.82 | - | 5432 |
| Monitoring DB | 10.128.0.86 | - | 27017 |
| Productos MS | 10.128.0.84 | (verificar) | 8080 |
| Monitoring MS | 10.128.0.85 | (verificar) | 8080 |

---

## 🗑️ Limpieza (Opcional)

Si quieres eliminar toda la infraestructura:

```bash
terraform destroy
```

**⚠️ ADVERTENCIA**: Esto eliminará TODOS los recursos creados.

---

## 📚 Recursos Adicionales

- **Documentación de Terraform**: https://www.terraform.io/docs
- **Documentación de Kong**: https://docs.konghq.com/

---

¡Listo! Tu infraestructura de microservicios está desplegada y funcionando. 🎉

