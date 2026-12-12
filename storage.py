import sys
import boto3
from config import StorageConfig


def get_client(cfg):
    return boto3.client(
        "s3",
        endpoint_url=cfg.endpoint,
        aws_access_key_id=cfg.access_key,
        aws_secret_access_key=cfg.secret_key,
        region_name=cfg.region,
    )


def create_bucket(client, bucket):
    names = [b["Name"] for b in client.list_buckets().get("Buckets", [])]
    if bucket not in names:
        client.create_bucket(Bucket=bucket)
        print("Создан bucket:", bucket)
    else:
        print("Bucket уже есть:", bucket)


def upload(client, bucket, path, key):
    client.upload_file(path, bucket, key, ExtraArgs={"Metadata": {"project": "library-cloud", "type": "catalog"}})
    print("Загружен файл", path, "->", key)


def list_objects(client, bucket, prefix=""):
    resp = client.list_objects_v2(Bucket=bucket, Prefix=prefix)
    items = resp.get("Contents", [])
    print(f"Объекты в {bucket}/{prefix}: {len(items)}")
    for obj in items:
        print("  -", obj["Key"], obj["Size"], "байт")
    return [obj["Key"] for obj in items]


def download(client, bucket, key, path):
    client.download_file(bucket, key, path)
    head = client.head_object(Bucket=bucket, Key=key)
    print("Скачан файл", key, "->", path, "| метаданные:", head.get("Metadata"))


def delete(client, bucket, key):
    client.delete_object(Bucket=bucket, Key=key)
    print("Удален объект", key)


if __name__ == "__main__":
    cfg = StorageConfig()
    s3 = get_client(cfg)
    create_bucket(s3, cfg.bucket)
    upload(s3, cfg.bucket, "data/books.csv", "catalog/books.csv")
    upload(s3, cfg.bucket, "data/books.csv", "test/tmp.csv")
    list_objects(s3, cfg.bucket, "catalog/")
    download(s3, cfg.bucket, "catalog/books.csv", "downloaded_books.csv")
    same = open("data/books.csv", "rb").read() == open("downloaded_books.csv", "rb").read()
    print("Файл совпадает с исходным:", same)
    delete(s3, cfg.bucket, "test/tmp.csv")
    list_objects(s3, cfg.bucket)
    sys.exit(0 if same else 1)
