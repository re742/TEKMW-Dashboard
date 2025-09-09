import dropbox
import jaydebeapi
import requests
from werkzeug.utils import secure_filename
from config import (
    DROPBOX_CLIENT_ID, DROPBOX_CLIENT_SECRET, DROPBOX_REFRESH_TOKEN, DB_CONFIG,DROPBOX_UPLOAD_FOLDER
)


def get_fresh_access_token():
    token_url = "https://api.dropboxapi.com/oauth2/token"
    data = {
        "grant_type": "refresh_token",
        "refresh_token": DROPBOX_REFRESH_TOKEN,
        "client_id": DROPBOX_CLIENT_ID,
        "client_secret": DROPBOX_CLIENT_SECRET
    }

    try:
        response = requests.post(token_url, data=data)
        response.raise_for_status()
        return response.json()["access_token"]
    except requests.exceptions.RequestException as e:
        print("❌ Dropbox token refresh failed:", e)
        return None

def upload_to_dropbox(file, filename, email):
    if not file or file.filename.strip() == '':
        raise ValueError("No file provided for upload.")
    
    username = email.split('@')[0]
    filename = f"{username}_{secure_filename(filename)}"
    file_path = f"{DROPBOX_UPLOAD_FOLDER}/{filename}"
    data = file.read()

    access_token = get_fresh_access_token()
    if not access_token:
        raise Exception("Dropbox access token could not be refreshed.")

    dbx = dropbox.Dropbox(access_token)
    dbx.files_upload(data, file_path, mode=dropbox.files.WriteMode.overwrite)

    try:
        shared_link_metadata = dbx.sharing_create_shared_link_with_settings(file_path)
        return shared_link_metadata.url.replace("?dl=0", "?raw=1"), filename
    except dropbox.exceptions.ApiError as e:
        if e.error.is_shared_link_already_exists():
            links = dbx.sharing_list_shared_links(path=file_path, direct_only=True)
            if links.links:
                return links.links[0].url.replace("?dl=0", "?raw=1"), filename
        print("Dropbox upload error:", e)
        raise e


def delete_from_dropbox(filename):
    access_token = get_fresh_access_token()
    if not access_token:
        print("❌ Cannot delete: failed to get access token.")
        return False

    try:
        dbx = dropbox.Dropbox(access_token)
        file_path = f"{DROPBOX_UPLOAD_FOLDER}/{filename}"
        dbx.files_delete_v2(file_path)
        return True
    except dropbox.exceptions.ApiError as e:
        print("Error deleting from Dropbox:", e)
        return False


def list_uploaded_files(path='/tek'):
    access_token = get_fresh_access_token()
    if not access_token:
        print("❌ Cannot list files: failed to get access token.")
        return []

    try:
        dbx = dropbox.Dropbox(access_token)
        result = dbx.files_list_folder(path)
        return [entry.name for entry in result.entries if isinstance(entry, dropbox.files.FileMetadata)]
    except Exception as e:
        print(f"Error listing files: {e}")
        return []


def get_dropbox_url(filename):
    access_token = get_fresh_access_token()
    if not access_token:
        print("❌ Cannot get link: failed to get access token.")
        return None

    try:
        dbx = dropbox.Dropbox(access_token)
        file_path = f"{DROPBOX_UPLOAD_FOLDER}/{filename}"
        links = dbx.sharing_list_shared_links(path=file_path, direct_only=True)
        if links.links:
            return links.links[0].url.replace("?dl=0", "?raw=1")
    except Exception as e:
        print("Error getting Dropbox link:", e)
    return None
