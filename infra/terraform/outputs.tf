output "vpc_id" {
  description = "ID of the VPC"
  value       = aws_vpc.main.id
}

output "public_subnet_id" {
  description = "ID of the public subnet"
  value       = aws_subnet.public.id
}

output "jenkins_public_ip" {
  description = "Public IP of the Jenkins server"
  value       = aws_instance.jenkins.public_ip
}

output "k3s_public_ip" {
  description = "Public IP of the k3s server"
  value       = aws_instance.k3s.public_ip
}

output "ssh_user" {
  description = "Default SSH user of the Ubuntu image"
  value       = "ubuntu"
}
