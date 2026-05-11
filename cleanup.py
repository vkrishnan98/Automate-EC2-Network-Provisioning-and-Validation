import boto3

ec2 = boto3.resource('ec2')

INSTANCE_ID = "replace"
SG_ID = "replace"
SUBNET_ID = "replace"
VPC_ID = "replace"
IGW_ID = "replace"

print("Terminating instance...")
instance = ec2.Instance(INSTANCE_ID)
instance.terminate()
instance.wait_until_terminated()

print("Deleting security group...")
ec2.SecurityGroup(SG_ID).delete()

print("Deleting subnet...")
ec2.Subnet(SUBNET_ID).delete()

print("Detaching and deleting internet gateway...")
vpc = ec2.Vpc(VPC_ID)
vpc.detach_internet_gateway(
    InternetGatewayId=IGW_ID
)

ec2.InternetGateway(IGW_ID).delete()

print("Deleting VPC...")
vpc.delete()

print("Cleanup complete.")
