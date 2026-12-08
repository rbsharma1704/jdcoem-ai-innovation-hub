# Insecure Cloud VPC Blueprint to scan & harden with Trivy/Checkov (SWE-NET-701)
resource "aws_vpc" "campus_vpc" {
  cidr_block = "10.0.0.0/16"
  tags = { Name = "jdcoem-campus-vpc" }
}

resource "aws_security_group" "web_sg" {
  name   = "web-sg"
  vpc_id = aws_vpc.campus_vpc.id

  # BUG: Exposes SSH port 22 to the entire public internet (0.0.0.0/0)!
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_s3_bucket" "student_uploads" {
  bucket = "jdcoem-student-demo-bucket"
}
