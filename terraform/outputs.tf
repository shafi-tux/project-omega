# ──────────────────────────────────────────────────
# Outputs
# ──────────────────────────────────────────────────

output "instance_id" {
  description = "EC2 instance ID"
  value       = aws_instance.app.id
}

output "public_ip" {
  description = "Public IP address (Elastic IP)"
  value       = aws_eip.app_ip.public_ip
}

output "public_dns" {
  description = "Public DNS name of the instance"
  value       = aws_instance.app.public_dns
}

output "site_url" {
  description = "URL of the live site"
  value       = "http://${aws_eip.app_ip.public_ip}"
}

output "health_url" {
  description = "Health dashboard URL"
  value       = "http://${aws_eip.app_ip.public_ip}/health"
}

output "ssh_command" {
  description = "Command to SSH into the instance"
  value       = "ssh -i ${var.ssh_public_key_path} ubuntu@${aws_eip.app_ip.public_ip}"
}

output "eip_allocation_id" {
  description = "Elastic IP allocation ID (for GitHub Actions EC2_HOST secret)"
  value       = aws_eip.app_ip.id
}

output "ssh_key_name" {
  description = "Name of the AWS key pair"
  value       = aws_key_pair.deployer.key_name
}

output "security_group_id" {
  description = "Security group ID (add to GitHub Actions if restricting SSH)"
  value       = aws_security_group.app.id
}
