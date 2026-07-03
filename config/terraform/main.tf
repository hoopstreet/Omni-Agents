# Initial Terraform structure for GCP infrastructure provisioning
terraform {
  required_providers {
    google = {
      source = "hashicorp/google"
      version = ">= 4.0"
    }
  }
}

provider "google" {
  project = "06c9fc45-aa64-4178-90a1-6ba23ffdc2e4"
  region  = "us-central1"
}

resource "google_storage_bucket" "omni_agents_data" {
  name     = "omni-agents-data-${var.project_id}"
  location = "US"
}

resource "google_cloud_run_service" "omni_agents_gateway" {
  name     = "omni-agents-gateway"
  location = "us-central1"

  template {
    spec {
      containers {
        image = "gcr.io/cloudrun/hello" # Placeholder image
      }
    }
  }
}

variable "project_id" {
  default = "06c9fc45-aa64-4178-90a1-6ba23ffdc2e4"
}
