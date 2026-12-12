output "deployment_file" {
  description = "Путь к управляемому файлу"
  value       = local_file.deployment_info.filename
}
