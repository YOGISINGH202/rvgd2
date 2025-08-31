# Rajasthan Voice Tour Guide - AWS Infrastructure

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
  }
  
  required_version = ">= 1.0"
}

provider "aws" {
  region = var.aws_region
}

provider "kubernetes" {
  host                   = module.eks.cluster_endpoint
  cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    command     = "aws"
    args        = ["eks", "get-token", "--cluster-name", module.eks.cluster_name]
  }
}

# EKS Cluster Module
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 19.0"

  cluster_name    = var.cluster_name
  cluster_version = "1.27"

  vpc_id     = module.vpc.vpc_id
  subnet_ids = module.vpc.private_subnets

  eks_managed_node_groups = {
    general = {
      desired_size = 2
      min_size     = 1
      max_size     = 10

      instance_types = ["t3.medium"]
      capacity_type  = "SPOT"
    }
    
    critical = {
      desired_size = 1
      min_size     = 1
      max_size     = 5

      instance_types = ["t3.large"]
      capacity_type  = "ON_DEMAND"
    }
  }

  cluster_endpoint_public_access  = true
  cluster_endpoint_private_access = true

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# VPC Module
module "vpc" {
  source  = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "${var.cluster_name}-vpc"
  cidr = "10.0.0.0/16"

  azs             = var.availability_zones
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

  enable_nat_gateway   = true
  single_nat_gateway   = true
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# RDS PostgreSQL with PostGIS
resource "aws_db_instance" "postgres" {
  identifier             = "${var.cluster_name}-postgres"
  engine                 = "postgres"
  engine_version         = "13.7"
  instance_class         = "db.t3.medium"
  allocated_storage      = 20
  storage_type           = "gp2"
  storage_encrypted      = true
  username               = var.db_username
  password               = var.db_password
  db_name                = var.db_name
  parameter_group_name   = aws_db_parameter_group.postgis.name
  option_group_name      = aws_db_option_group.postgis.name
  publicly_accessible    = false
  skip_final_snapshot    = true
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "sun:04:00-sun:05:00"

  vpc_security_group_ids = [aws_security_group.database.id]
  db_subnet_group_name   = aws_db_subnet_group.database.name

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# PostGIS Parameter Group
resource "aws_db_parameter_group" "postgis" {
  name   = "${var.cluster_name}-postgis-params"
  family = "postgres13"

  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# PostGIS Option Group
resource "aws_db_option_group" "postgis" {
  name                     = "${var.cluster_name}-postgis-options"
  option_group_description = "PostGIS support"
  engine_name              = "postgres"
  major_engine_version     = "13"

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# Redis ElastiCache
resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "${var.cluster_name}-redis"
  engine               = "redis"
  node_type            = "cache.t3.micro"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis6.x"
  engine_version       = "6.2"
  port                 = 6379
  subnet_group_name    = aws_elasticache_subnet_group.redis.name
  security_group_ids   = [aws_security_group.redis.id]

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# S3 Bucket for file storage
resource "aws_s3_bucket" "tour_files" {
  bucket = "${var.cluster_name}-files-${random_string.bucket_suffix.result}"

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

resource "aws_s3_bucket_versioning" "tour_files" {
  bucket = aws_s3_bucket.tour_files.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "tour_files" {
  bucket = aws_s3_bucket.tour_files.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "random_string" "bucket_suffix" {
  length  = 8
  special = false
  upper   = false
}

# Security Groups
resource "aws_security_group" "database" {
  name        = "${var.cluster_name}-database-sg"
  description = "Security group for PostgreSQL database"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = [module.vpc.vpc_cidr_block]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

resource "aws_security_group" "redis" {
  name        = "${var.cluster_name}-redis-sg"
  description = "Security group for Redis"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port   = 6379
    to_port     = 6379
    protocol    = "tcp"
    cidr_blocks = [module.vpc.vpc_cidr_block]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# Subnet Groups
resource "aws_db_subnet_group" "database" {
  name       = "${var.cluster_name}-db-subnets"
  subnet_ids = module.vpc.private_subnets

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

resource "aws_elasticache_subnet_group" "redis" {
  name       = "${var.cluster_name}-redis-subnets"
  subnet_ids = module.vpc.private_subnets

  tags = {
    Environment = var.environment
    Project     = "rajasthan-tour-guide"
  }
}

# Kubernetes Addons
resource "kubernetes_namespace" "tour_guide" {
  metadata {
    name = var.k8s_namespace

    labels = {
      environment = var.environment
      project     = "rajasthan-tour-guide"
    }
  }
}

# Kubernetes Secrets
resource "kubernetes_secret" "app_secrets" {
  metadata {
    name      = "rajasthan-secrets"
    namespace = var.k8s_namespace
  }

  data = {
    "database-url"      = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.endpoint}/${var.db_name}"
    "redis-url"         = "redis://${aws_elasticache_cluster.redis.cache_nodes[0].address}:${aws_elasticache_cluster.redis.cache_nodes[0].port}"
    "jwt-secret"        = var.jwt_secret
    "aws-access-key"    = var.aws_access_key
    "aws-secret-key"    = var.aws_secret_key
  }

  type = "Opaque"
}

# Load Balancer for external access
resource "kubernetes_service" "load_balancer" {
  metadata {
    name      = "rajasthan-tour-lb"
    namespace = var.k8s_namespace
  }

  spec {
    selector = {
      app = "rajasthan-tour-guide"
      tier = "backend"
    }

    port {
      port        = 80
      target_port = 8000
      protocol    = "TCP"
    }

    type = "LoadBalancer"
  }
}