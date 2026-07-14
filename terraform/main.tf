# ──────────────────────────────────────────────────
# Bangla News Aggregator — Terraform Configuration
# ──────────────────────────────────────────────────

terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  backend "s3" {
		bucket = "sb-660348065846-us-east-1-an"
		key = "project-omega/terraform.tfstate"
		region = "us-east-1"
		use_lockfile = true
		encrypt = true
	}
}

provider "aws" {
  region = var.aws_region
}

# ── SSH Key Pair ──────────────────────────────────
# Uses the public key from this machine (~/.ssh/id_ed25519.pub)

resource "aws_key_pair" "deployer" {
  key_name   = "bangla-news-${var.environment}"
  public_key = file(var.ssh_public_key_path)
}

# ── Security Group ────────────────────────────────

resource "aws_security_group" "app" {
  name        = "bangla-news-${var.environment}"
  description = "Allow SSH, HTTP, and HTTPS"

  ingress {
    description = "SSH"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTP"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "HTTPS"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name        = "bangla-news-${var.environment}"
    Environment = var.environment
  }
}

# ── EC2 Instance ──────────────────────────────────

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
}

resource "aws_instance" "app" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  key_name               = aws_key_pair.deployer.key_name
  vpc_security_group_ids = [aws_security_group.app.id]

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    tags = {
      Name = "bangla-news-root-${var.environment}"
    }
  }

  # User data: the setup script with REPO_URL filled in
  user_data = base64encode(templatefile("${path.module}/templates/setup.sh.tpl", {
    repo_url = var.repo_url
  }))

  tags = {
    Name        = "bangla-news-${var.environment}"
    Environment = var.environment
  }
}

resource "aws_eip" "app_ip" {
	instance = aws_instance.app.id
	domain = "vpc"
}
