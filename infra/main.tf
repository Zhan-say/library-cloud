terraform {
  required_version = ">= 1.6.0"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

resource "local_file" "deployment_info" {
  filename = "${path.module}/generated/${var.environment}-deployment.txt"
  content  = <<-EOT
    project=${var.project_name}
    environment=${var.environment}
    replicas=${var.replicas}
    owner=${var.owner}
  EOT
}
