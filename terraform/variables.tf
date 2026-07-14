# ──────────────────────────────────────────────────
# Input Variables
# ──────────────────────────────────────────────────

variable "aws_region" {
  description = "AWS region to deploy into"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name (e.g. dev, prod)"
  type        = string
  default     = "prod"
}

variable "instance_type" {
  description = "EC2 instance type (2GB+ RAM needed for PyTorch + E5 model)"
  type        = string
  default     = "t3.small"

  validation {
    condition     = can(regex("^t[3-4]|^t2\\.", var.instance_type))
    error_message = "Use a t3/t4/t2 instance with at least 2GB RAM."
  }
}

variable "repo_url" {
  description = "GitHub repo URL to clone on the instance"
  type        = string
  # No default — must be provided (e.g. "https://github.com/user/project-omega.git")
}

variable "ssh_public_key_path" {
  description = "Path to the SSH public key to use for EC2 access"
  type        = string
  default     = "~/.ssh/id_ed25519.pub"
}
