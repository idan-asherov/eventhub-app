resource "aws_iam_user" "ci" {
  name = "${var.project_name}-ci"
}

data "aws_iam_policy_document" "ci_ecr" {
  statement {
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:InitiateLayerUpload",
      "ecr:UploadLayerPart",
      "ecr:CompleteLayerUpload",
      "ecr:PutImage",
      "ecr:BatchGetImage",
      "ecr:GetDownloadUrlForLayer",
    ]
    resources = [for repo in aws_ecr_repository.app : repo.arn]
  }
}

resource "aws_iam_user_policy" "ci_ecr" {
  name   = "${var.project_name}-ci-ecr-push"
  user   = aws_iam_user.ci.name
  policy = data.aws_iam_policy_document.ci_ecr.json
}
