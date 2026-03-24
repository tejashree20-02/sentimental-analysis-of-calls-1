"""
Azure Blob Storage Service
"""

import os
from datetime import datetime

# Try to import Azure SDK
try:
    from azure.storage.blob import BlobServiceClient, generate_blob_sas, BlobSasPermissions
    AZURE_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: Azure SDK not installed")
    print("   Install with: pip install azure-storage-blob")
    AZURE_AVAILABLE = False

# Get Azure credentials from environment
AZURE_STORAGE_CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING", "")
AZURE_CONTAINER_NAME = os.getenv("AZURE_CONTAINER_NAME", "audio-files")

async def upload_to_storage(file_path, file_name=None):
    """
    Upload file to Azure Blob Storage
    
    Args:
        file_path (str): Local file path
        file_name (str): Name for blob (optional)
    
    Returns:
        str: Blob URL
    """
    if file_name is None:
        file_name = os.path.basename(file_path)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    try:
        if AZURE_AVAILABLE and AZURE_STORAGE_CONNECTION_STRING:
            # Upload to Azure
            return await upload_to_azure(file_path, file_name)
        else:
            # Demo mode: Return local file URL
            return upload_demo(file_path, file_name)
    
    except Exception as e:
        print(f"❌ Error uploading to storage: {e}")
        # Fallback to demo
        return upload_demo(file_path, file_name)

async def upload_to_azure(file_path, file_name):
    """Upload to Azure Blob Storage"""
    try:
        print(f"📤 Uploading to Azure: {file_name}")
        
        # Create blob service client
        blob_service_client = BlobServiceClient.from_connection_string(
            AZURE_STORAGE_CONNECTION_STRING
        )
        
        # Get container client
        container_client = blob_service_client.get_container_client(AZURE_CONTAINER_NAME)
        
        # Upload file
        with open(file_path, "rb") as data:
            blob_client = container_client.upload_blob(
                name=file_name,
                data=data,
                overwrite=True
            )
        
        blob_url = blob_client.url
        print(f"✅ Uploaded to Azure: {blob_url}")
        return blob_url
    
    except Exception as e:
        print(f"❌ Azure upload error: {e}")
        raise

def upload_demo(file_path, file_name):
    """
    Demo upload - simulates file storage
    In production, files are stored in Azure Blob Storage
    """
    try:
        file_size = os.path.getsize(file_path)
        timestamp = datetime.now().isoformat()
        
        # Create demo URL
        demo_url = f"https://demo.blob.core.windows.net/{AZURE_CONTAINER_NAME}/{timestamp}-{file_name}"
        
        print(f"📋 Demo Upload: {file_name} ({file_size / 1024:.1f}KB)")
        print(f"   URL: {demo_url}")
        
        return demo_url
    
    except Exception as e:
        print(f"❌ Error in demo upload: {e}")
        raise

async def delete_from_storage(blob_name):
    """Delete file from Azure Blob Storage"""
    try:
        if not AZURE_AVAILABLE or not AZURE_STORAGE_CONNECTION_STRING:
            print(f"📋 Demo Delete: {blob_name}")
            return True
        
        blob_service_client = BlobServiceClient.from_connection_string(
            AZURE_STORAGE_CONNECTION_STRING
        )
        
        container_client = blob_service_client.get_container_client(AZURE_CONTAINER_NAME)
        container_client.delete_blob(blob_name)
        
        print(f"✅ Deleted from Azure: {blob_name}")
        return True
    
    except Exception as e:
        print(f"❌ Error deleting from storage: {e}")
        return False

async def list_files(prefix=None):
    """List files in storage"""
    try:
        if not AZURE_AVAILABLE or not AZURE_STORAGE_CONNECTION_STRING:
            print(f"📋 Demo List: prefix={prefix}")
            return []
        
        blob_service_client = BlobServiceClient.from_connection_string(
            AZURE_STORAGE_CONNECTION_STRING
        )
        
        container_client = blob_service_client.get_container_client(AZURE_CONTAINER_NAME)
        
        blobs = container_client.list_blobs(name_starts_with=prefix)
        return [blob.name for blob in blobs]
    
    except Exception as e:
        print(f"❌ Error listing files: {e}")
        return []

def get_blob_sas_url(blob_name, expiry_hours=1):
    """
    Get SAS URL for secure blob access
    
    Args:
        blob_name (str): Blob name
        expiry_hours (int): URL expiry time in hours
    
    Returns:
        str: SAS URL
    """
    try:
        if not AZURE_AVAILABLE or not AZURE_STORAGE_CONNECTION_STRING:
            return f"https://demo.blob.core.windows.net/{AZURE_CONTAINER_NAME}/{blob_name}"
        
        from datetime import timedelta
        
        sas_token = generate_blob_sas(
            account_name=BlobServiceClient.from_connection_string(
                AZURE_STORAGE_CONNECTION_STRING
            ).account_name,
            container_name=AZURE_CONTAINER_NAME,
            blob_name=blob_name,
            account_key=extract_account_key(AZURE_STORAGE_CONNECTION_STRING),
            permission=BlobSasPermissions(read=True),
            expiry=datetime.utcnow() + timedelta(hours=expiry_hours)
        )
        
        blob_url = f"https://{BlobServiceClient.from_connection_string(AZURE_STORAGE_CONNECTION_STRING).account_name}.blob.core.windows.net/{AZURE_CONTAINER_NAME}/{blob_name}?{sas_token}"
        return blob_url
    
    except Exception as e:
        print(f"❌ Error generating SAS URL: {e}")
        return ""

def extract_account_key(connection_string):
    """Extract account key from connection string"""
    parts = connection_string.split(";")
    for part in parts:
        if part.startswith("AccountKey="):
            return part.split("=")[1]
    return ""

def create_container_if_not_exists():
    """Create container if it doesn't exist"""
    try:
        if not AZURE_AVAILABLE or not AZURE_STORAGE_CONNECTION_STRING:
            print(f"📋 Demo Container: {AZURE_CONTAINER_NAME}")
            return True
        
        blob_service_client = BlobServiceClient.from_connection_string(
            AZURE_STORAGE_CONNECTION_STRING
        )
        
        try:
            container_client = blob_service_client.create_container(
                name=AZURE_CONTAINER_NAME
            )
            print(f"✅ Created container: {AZURE_CONTAINER_NAME}")
        except:
            # Container may already exist
            pass
        
        return True
    
    except Exception as e:
        print(f"❌ Error creating container: {e}")
        return False
