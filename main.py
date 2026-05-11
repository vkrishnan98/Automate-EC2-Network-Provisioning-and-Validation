import boto3
import requests

ec2 = boto3.resource('ec2')
ec2_client = boto3.client('ec2')


def get_my_ip():
    return requests.get("https://api.ipify.org").text + "/32"


def get_latest_amazon_linux_ami():
    response = ec2_client.describe_images(
        Owners=['amazon'],
        Filters=[
            {'Name': 'name',
             'Values': ['amzn2-ami-hvm-*-x86_64-gp2']},
            {'Name': 'state',
             'Values': ['available']}
        ]
    )

    images = sorted(
        response['Images'],
        key=lambda x: x['CreationDate'],
        reverse=True
    )

    return images[0]['ImageId']


# Dynamic values
my_ip = get_my_ip()
ami_id = get_latest_amazon_linux_ami()

print("Using IP:", my_ip)
print("Using AMI:", ami_id)


# Create VPC
vpc = ec2.create_vpc(CidrBlock='10.0.0.0/16')
vpc.wait_until_available()

print("VPC:", vpc.id)


# Create subnet
subnet = ec2.create_subnet(
    VpcId=vpc.id,
    CidrBlock='10.0.1.0/24'
)

print("Subnet:", subnet.id)


# Create security group
sg = ec2.create_security_group(
    GroupName='test-sg',
    Description='Allow SSH and ICMP',
    VpcId=vpc.id
)


# Authorize ingress
sg.authorize_ingress(
    IpPermissions=[
        {
            'IpProtocol': 'tcp',
            'FromPort': 22,
            'ToPort': 22,
            'IpRanges': [{'CidrIp': my_ip}]
        },
        {
            'IpProtocol': 'icmp',
            'FromPort': -1,
            'ToPort': -1,
            'IpRanges': [{'CidrIp': my_ip}]
        }
    ]
)

print("Security Group:", sg.id)


# Launch instance
instance = ec2.create_instances(
    ImageId=ami_id,
    MinCount=1,
    MaxCount=1,
    InstanceType='t2.micro',
    NetworkInterfaces=[{
        'SubnetId': subnet.id,
        'DeviceIndex': 0,
        'AssociatePublicIpAddress': True,
        'Groups': [sg.id]
    }]
)

inst = instance[0]

print("Launching:", inst.id)

inst.wait_until_running()
inst.reload()

print("Public IP:", inst.public_ip_address)
