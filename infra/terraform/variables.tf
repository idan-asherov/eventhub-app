variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "eu-central-1"
}

variable "aws_profile" {
  description = "Local AWS CLI profile used by Terraform (no keys in code)"
  type        = string
  default     = "eventhub"
}

variable "project_name" {
  description = "Name prefix and tag for all resources"
  type        = string
  default     = "eventhub"
}

variable "vpc_cidr" {
  description = "CIDR block of the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block of the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "admin_cidr" {
  description = "Admin address (CIDR) allowed to reach SSH and management ports. Set in terraform.tfvars."
  type        = string
}

variable "ssh_public_key_path" {
  description = "Path to the SSH public key uploaded to AWS"
  type        = string
  default     = "~/.ssh/eventhub.pub"
}

variable "jenkins_instance_type" {
  description = "EC2 instance type for the Jenkins server"
  type        = string
  default     = "t3.medium"
}

variable "k3s_instance_type" {
  description = "EC2 instance type for the k3s server"
  type        = string
  default     = "t3.small"
}

variable "root_volume_size" {
  description = "Root volume size in GB"
  type        = number
  default     = 20
}

variable "backup_bucket_name" {
  description = "Globally unique S3 bucket name for MongoDB backups"
  type        = string
  default     = "eventhub-backups-538379554611"
}
