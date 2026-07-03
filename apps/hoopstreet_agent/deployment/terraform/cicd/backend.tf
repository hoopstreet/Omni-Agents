terraform {
  backend "gcs" {
    bucket = "gen-lang-client-0858104914-terraform-state"
    prefix = "Omni-Agents/prod"
  }
}
