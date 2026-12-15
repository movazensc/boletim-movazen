"""Baixa da pasta _publicar do Drive o boletim-movazen-*.html mais recente e grava em site/index.html."""
import io
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

chave = os.environ.get("GDRIVE_SA_KEY", "").strip()
pasta = os.environ["PASTA_PUBLICAR"]
if not chave:
    sys.exit("Falta o segredo GDRIVE_SA_KEY no repositório.")

cred = service_account.Credentials.from_service_account_info(
    json.loads(chave), scopes=["https://www.googleapis.com/auth/drive.readonly"]
)
drive = build("drive", "v3", credentials=cred, cache_discovery=False)
q = f"'{pasta}' in parents and name contains 'boletim-movazen-' and trashed = false"
arquivos = drive.files().list(
    q=q, fields="files(id,name,modifiedTime)", pageSize=200,
    supportsAllDrives=True, includeItemsFromAllDrives=True,
).execute().get("files", [])
arquivos = [a for a in arquivos if a["name"].endswith(".html")]
if not arquivos:
    sys.exit("Nenhum boletim-movazen-*.html na pasta _publicar (confira se ela foi compartilhada com a conta de serviço).")

escolhido = sorted(arquivos, key=lambda a: (a["name"], a["modifiedTime"]))[-1]
os.makedirs("site", exist_ok=True)
with io.FileIO("site/index.html", "wb") as destino:
    baixa = MediaIoBaseDownload(destino, drive.files().get_media(fileId=escolhido["id"]))
    pronto = False
    while not pronto:
        _, pronto = baixa.next_chunk()
open("site/.nojekyll", "w").close()
print("Publicando", escolhido["name"], "modificado em", escolhido["modifiedTime"])
