terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.30"
    }
  }
}
provider "kubernetes" {
  config_path = "~/.kube/config"
}
resource "kubernetes_namespace" "fraud" {
  metadata { name = "fraud-detection-tf" }
}
resource "kubernetes_deployment" "fraud_api" {
  metadata {
    name      = "fraud-api-tf"
    namespace = kubernetes_namespace.fraud.metadata[0].name
    labels = { app = "fraud-api-tf" }
  }
  spec {
    replicas = 2
    selector { match_labels = { app = "fraud-api-tf" } }
    template {
      metadata { labels = { app = "fraud-api-tf" } }
      spec {
        container {
          image = "fraud-detection-api:1.0"
          name  = "fraud-api"
          port { container_port = 8000 }
        }
      }
    }
  }
}
resource "kubernetes_service" "fraud_api" {
  metadata {
    name      = "fraud-api-tf"
    namespace = kubernetes_namespace.fraud.metadata[0].name
  }
  spec {
    selector = { app = "fraud-api-tf" }
    port {
  port        = 8000
  target_port = 8000
}
    type = "NodePort"
  }
}
