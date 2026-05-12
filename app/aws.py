import boto3
from flask import current_app

class AWSClient:
    def __init__(self, app=None):
        if app is not None:
            self.init_app(app)

    def init_app(self, app):
        self.endpoint_url = app.config['AWS_ENDPOINT_URL']
        self.region = app.config['AWS_REGION']
        self.access_key = app.config['AWS_ACCESS_KEY']
        self.secret_key = app.config['AWS_SECRET_KEY']

    def get_client(self, service_name):
        return boto3.client(
            service_name,
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region
        )

    def get_resource(self, service_name):
        return boto3.resource(
            service_name,
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region
        )

aws = AWSClient()
