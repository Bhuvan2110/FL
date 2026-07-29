provider "aws" {region = "us-east-1"; alias = "us_east"}
provider "aws" {region = "eu-west-1"; alias = "eu_west"}

resource "aws_route53_record" "api_eu" {
  zone_id = "Z123456"
  name    = "api.flplatform.io"
  type    = "A"
  geolocation_routing_policy { continent = "EU" }
  set_identifier = "eu-west"
}
