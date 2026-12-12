variable "project_name" {
  description = "Имя учебного проекта"
  type        = string
  default     = "library-cloud"
}

variable "environment" {
  description = "Контур развёртывания"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "test", "prod"], var.environment)
    error_message = "Допустимые значения: dev, test, prod."
  }
}

variable "replicas" {
  description = "Планируемое число реплик"
  type        = number
  default     = 3
  validation {
    condition     = var.replicas >= 1 && var.replicas <= 5
    error_message = "Количество реплик должно быть от 1 до 5."
  }
}

variable "owner" {
  description = "Условный идентификатор владельца (без персональных данных)"
  type        = string
  default     = "student-zh07"
}
