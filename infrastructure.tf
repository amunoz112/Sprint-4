# ***************** Universidad de los Andes ***********************
# ****** Departamento de Ingeniería de Sistemas y Computación ******
# ********** Arquitectura y diseño de Software - ISIS2503 **********
#
# Infraestructura para laboratorio de microservicios
# Elementos a desplegar:
# 1. Firewalls:
#    - msd-api-gateway
#    - msd-services-apps
#    - msd-services-apps-web
#    - msd-service-db
#    - msd-service-mongodb
# 2. Router y NAT:
#    - msd-router
#    - msd-nat
# 3. Instancias MVs:
#    - msd-kong-instance
#    - msd-productos-db (postgreSQL instalado y configurado)
#    - msd-monitoring-db (mongodb instalado y configurado)
#    - msd-productos-ms (Servicio productos descargado)
#    - msd-monitoring-ms (Servicio monitoring instalado y configurado)

terraform {
  required_version = ">= 0.12"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = "us-central1"
  zone    = "us-central1-a"
}

variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

# Firewall rules
resource "google_compute_firewall" "msd_api_gateway" {
  name    = "msd-api-gateway"
  network = "default"
  priority = 1000
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["8000"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["msd-api-gateway"]
}

resource "google_compute_firewall" "msd_services_apps" {
  name    = "msd-services-apps"
  network = "default"
  priority = 1000
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["8080"]
  }

  source_tags = ["msd-api-gateway"]
  target_tags = ["msd-services-firewall"]
}

resource "google_compute_firewall" "msd_services_apps_web" {
  name    = "msd-services-apps-web"
  network = "default"
  priority = 1000
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["8080"]
  }

  source_ranges = ["0.0.0.0/0"]
  target_tags   = ["msd-services-firewall"]
}

resource "google_compute_firewall" "msd_service_db" {
  name    = "msd-service-db"
  network = "default"
  priority = 1000
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["5432"]
  }

  source_tags = ["msd-services-firewall"]
  target_tags = ["msd-service-db"]
}

resource "google_compute_firewall" "msd_service_mongodb" {
  name    = "msd-service-mongodb"
  network = "default"
  priority = 1000
  direction = "INGRESS"

  allow {
    protocol = "tcp"
    ports    = ["27017"]
  }

  source_tags = ["msd-services-firewall"]
  target_tags = ["msd-service-mongodb"]
}

# Router y NAT
resource "google_compute_router" "msd_router" {
  name    = "msd-router"
  region  = "us-central1"
  network = "default"

  bgp {
    asn = 64514
  }
}

resource "google_compute_router_nat" "msd_nat" {
  name   = "msd-nat"
  router = google_compute_router.msd_router.name
  region = "us-central1"

  nat_ip_allocate_option             = "AUTO_ONLY"
  source_subnetwork_ip_ranges_to_nat = "ALL_SUBNETWORKS_ALL_IP_RANGES"
}

# Kong instance
resource "google_compute_instance" "msd_kong_instance" {
  name         = "msd-kong-instance"
  machine_type = "e2-micro"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "cos-cloud/cos-101-17162-463-8"
    }
  }

  network_interface {
    network = "default"
    network_ip = "10.128.0.81"
    access_config {
      // Ephemeral public IP
    }
  }

  tags = ["msd-api-gateway"]

  metadata = {
    startup-script = <<-EOF
          #!/bin/bash
          sudo mkdir /home/labs
          cd /home/labs
          sudo git clone https://github.com/ISIS2503/ISIS2503-Microservices-AppDjango.git
          cd ISIS2503-Microservices-AppDjango
          docker network create kong-net
          docker run -d --name kong --network=kong-net --restart=always \
          -v "$(pwd):/kong/declarative/" -e "KONG_DATABASE=off" \
          -e "KONG_DECLARATIVE_CONFIG=/kong/declarative/kong.yaml" \
          -p 8000:8000 kong/kong-gateway
    EOF
  }
}

# Database instances
resource "google_compute_instance" "msd_productos_db" {
  name         = "msd-productos-db"
  machine_type = "e2-micro"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "cos-cloud/cos-101-17162-463-8"
    }
  }

  network_interface {
    network = "default"
    network_ip = "10.128.0.82"
  }

  tags = ["msd-service-db"]

  metadata = {
    startup-script = <<-EOF
          #!/bin/bash
          docker run --restart=always -d -e POSTGRES_USER=productos_user -e POSTGRES_DB=productos_db -e POSTGRES_PASSWORD=isis2503 -p 5432:5432 --name productos-db postgres
    EOF
  }
}

resource "google_compute_instance" "msd_monitoring_db" {
  name         = "msd-monitoring-db"
  machine_type = "e2-micro"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "cos-cloud/cos-101-17162-463-8"
    }
  }

  network_interface {
    network = "default"
    network_ip = "10.128.0.86"
  }

  tags = ["msd-service-mongodb"]

  metadata = {
    startup-script = <<-EOF
          #!/bin/bash
          docker run --restart=always -d --name monitoring-db -p 27017:27017 \
                            -e MONGO_INITDB_ROOT_USERNAME=monitoring_user \
                            -e MONGO_INITDB_ROOT_PASSWORD=isis2503 \
                            -e MONGO_INITDB_DATABASE=pedidos_db \
                            mongo:4.4
    EOF
  }
}

# Service instances
resource "google_compute_instance" "msd_productos_ms" {
  name         = "msd-productos-ms"
  machine_type = "e2-micro"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "cos-cloud/cos-101-17162-463-8"
    }
  }

  network_interface {
    network = "default"
    network_ip = "10.128.0.84"
    access_config {
      // Ephemeral public IP
    }
  }

  tags = ["msd-services-firewall"]

  metadata = {
    startup-script = <<-EOF
          #!/bin/bash
          sudo mkdir /home/labs
          cd /home/labs
          sudo git clone https://github.com/ISIS2503/ISIS2503-Microservices-AppDjango.git
          cd ISIS2503-Microservices-AppDjango/productos
    EOF
  }
}

resource "google_compute_instance" "msd_monitoring_ms" {
  name         = "msd-monitoring-ms"
  machine_type = "e2-micro"
  zone         = "us-central1-a"

  boot_disk {
    initialize_params {
      image = "ubuntu-os-cloud/ubuntu-2004-focal-v20240307b"
    }
  }

  network_interface {
    network = "default"
    network_ip = "10.128.0.85"
    access_config {
      // Ephemeral public IP
    }
  }

  tags = ["msd-services-firewall"]

  metadata = {
    startup-script = <<-EOF
          #!/bin/bash
          sudo apt-get update
          sudo apt install python3-pip -y
          sudo mkdir /home/labs
          cd /home/labs
          sudo git clone https://github.com/ISIS2503/ISIS2503-Microservices-AppDjango.git
          cd ISIS2503-Microservices-AppDjango/monitoring
          sudo pip3 install -r requirements.txt
          sudo python3 manage.py makemigrations
          sudo python3 manage.py migrate
    EOF
  }
}
