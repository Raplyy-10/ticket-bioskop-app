import boto3
import os

# AWS Configuration for LocalStack
AWS_CONFIG = {
    "endpoint_url": os.environ.get('AWS_ENDPOINT_URL') or "http://127.0.0.1:4566",
    "aws_access_key_id": "test",
    "aws_secret_access_key": "test",
    "region_name": "us-east-1"
}

def init_s3():
    s3 = boto3.client("s3", **AWS_CONFIG)
    bucket_name = "ticketra-assets"
    
    try:
        s3.create_bucket(Bucket=bucket_name)
        print(f"Bucket {bucket_name} created.")
    except:
        print(f"Bucket {bucket_name} already exists.")

    # Upload local images to S3
    image_dir = "static/img"
    for img in ["movie1.png", "movie2.png", "movie3.png", "movie4.png"]:
        path = os.path.join(image_dir, img)
        if os.path.exists(path):
            # Check if object already exists in S3 to avoid overwriting
            try:
                s3.head_object(Bucket=bucket_name, Key=f"posters/{img}")
                print(f"Object posters/{img} already exists in S3, skipping upload.")
            except:
                s3.upload_file(path, bucket_name, f"posters/{img}", ExtraArgs={'ACL': 'public-read'})
                print(f"Uploaded {img} to S3.")

def init_dynamodb():
    dynamodb = boto3.resource("dynamodb", **AWS_CONFIG)
    client = boto3.client("dynamodb", **AWS_CONFIG)
    
    existing_tables = client.list_tables()['TableNames']

    def create_table_if_not_exists(table_name, key_schema, attr_defs):
        if table_name in existing_tables:
            print(f"Table {table_name} already exists.")
            return dynamodb.Table(table_name)
        
        print(f"Creating table {table_name}...")
        table = dynamodb.create_table(
            TableName=table_name,
            KeySchema=key_schema,
            AttributeDefinitions=attr_defs,
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        table.wait_until_exists()
        print(f"Table {table_name} created.")
        return table

    # Movies Table
    movies_table = create_table_if_not_exists(
        'Movies',
        [{'AttributeName': 'id', 'KeyType': 'HASH'}],
        [{'AttributeName': 'id', 'AttributeType': 'N'}]
    )

    # Seed Movies if table is empty
    if movies_table.scan(Limit=1).get('Count', 0) == 0:
        movies_data = [
            {"id": 1, "title": "Interstellar: Remastered", "genre": "Fiksi Ilmiah, Petualangan", "rating": "9.0", "image_key": "posters/movie1.png", "duration": "2j 49m", "synopsis": "Ketika Bumi tidak lagi bisa ditinggali, sebuah tim yang terdiri dari mantan pilot dan ilmuwan melakukan perjalanan melintasi lubang cacing untuk mencari rumah baru bagi umat manusia.", "cast": "Matthew McConaughey, Anne Hathaway", "schedules": ["12:00", "15:30", "19:00"]},
            {"id": 2, "title": "Dune: Part Two", "genre": "Aksi, Fiksi Ilmiah", "rating": "8.8", "image_key": "posters/movie2.png", "duration": "2j 46m", "synopsis": "Paul Atreides bersatu kembali dengan Chani dan suku Fremen saat berada dalam jalur peperangan untuk membalas dendam terhadap para konspirator yang menghancurkan keluarganya.", "cast": "Timothée Chalamet, Zendaya", "schedules": ["13:00", "16:45", "20:00"]},
            {"id": 3, "title": "Oppenheimer", "genre": "Biografi, Drama", "rating": "8.4", "image_key": "posters/movie3.png", "duration": "3j 0m", "synopsis": "Kisah ilmuwan Amerika J. Robert Oppenheimer dan perannya dalam pengembangan bom atom.", "cast": "Cillian Murphy, Emily Blunt", "schedules": ["11:00", "14:30", "18:00"]},
            {"id": 4, "title": "The Dark Knight", "genre": "Aksi, Kriminal", "rating": "9.0", "image_key": "posters/movie4.png", "duration": "2j 32m", "synopsis": "Ketika ancaman yang dikenal sebagai Joker menebar malapetaka dan kekacauan bagi penduduk kota Gotham.", "cast": "Christian Bale, Heath Ledger", "schedules": ["14:00", "17:30", "20:45"]},
            {"id": 5, "title": "Spiderman: Across the Spiderverse", "genre": "Aksi, Fiksi Ilmiah", "rating": "8.7", "image_key": "posters/movie1.png", "duration": "2j 20m", "synopsis": "Miles Morales terlempar melintasi Multiverse, di mana ia bertemu dengan tim Spider-People yang bertugas melindungi keberadaannya.", "cast": "Shameik Moore, Hailee Steinfeld", "schedules": ["10:00", "13:30", "16:00"]},
            {"id": 6, "title": "The Batman", "genre": "Kriminal, Drama", "rating": "7.8", "image_key": "posters/movie4.png", "duration": "2j 56m", "synopsis": "Ketika seorang pembunuh berantai yang sadis mulai membunuh tokoh-tokoh politik kunci di Gotham, Batman terpaksa menyelidiki korupsi tersembunyi di kota tersebut.", "cast": "Robert Pattinson, Zoë Kravitz", "schedules": ["12:30", "16:00", "19:30"]}
        ]
        for movie in movies_data:
            movies_table.put_item(Item=movie)
        print("Movies seeded.")
    else:
        print("Movies table already has data, skipping seed.")

    # Users Table
    users_table = create_table_if_not_exists(
        'Users',
        [{'AttributeName': 'email', 'KeyType': 'HASH'}],
        [{'AttributeName': 'email', 'AttributeType': 'S'}]
    )
    
    # Seed Admin User if table is empty
    if users_table.scan(Limit=1).get('Count', 0) == 0:
        from werkzeug.security import generate_password_hash
        users_table.put_item(Item={
            'email': 'admin@ticketra.com',
            'password': generate_password_hash('admin123'),
            'role': 'admin'
        })
        print("Admin user seeded.")
    else:
        print("Users table already has data, skipping seed.")

    # Bookings Table
    create_table_if_not_exists(
        'Bookings',
        [{'AttributeName': 'id', 'KeyType': 'HASH'}],
        [{'AttributeName': 'id', 'AttributeType': 'S'}]
    )

    # Genres Table
    genres_table = create_table_if_not_exists(
        'Genres',
        [{'AttributeName': 'id', 'KeyType': 'HASH'}],
        [{'AttributeName': 'id', 'AttributeType': 'S'}]
    )

    # Seed Genres if table is empty
    if genres_table.scan(Limit=1).get('Count', 0) == 0:
        genres_data = [
            {"id": "Aksi", "name": "Aksi"},
            {"id": "Fiksi Ilmiah", "name": "Fiksi Ilmiah"},
            {"id": "Drama", "name": "Drama"},
            {"id": "Komedi", "name": "Komedi"},
            {"id": "Horor", "name": "Horor"},
            {"id": "Petualangan", "name": "Petualangan"},
            {"id": "Kriminal", "name": "Kriminal"},
            {"id": "Biografi", "name": "Biografi"}
        ]
        for g in genres_data:
            genres_table.put_item(Item=g)
        print("Genres seeded.")
    else:
        print("Genres table already has data, skipping seed.")

    # Studios Table
    studios_table = create_table_if_not_exists(
        'Studios',
        [{'AttributeName': 'id', 'KeyType': 'HASH'}],
        [{'AttributeName': 'id', 'AttributeType': 'S'}]
    )

    # Seed Studios if table is empty
    if studios_table.scan(Limit=1).get('Count', 0) == 0:
        def generate_seats(rows_list, cols_range):
            return [f"{r}{c}" for r in rows_list for c in cols_range]

        studios_data = [
            {
                "id": "Studio 1", 
                "name": "Studio 1", 
                "capacity": 50, 
                "seats": generate_seats(['A', 'B', 'C', 'D', 'E'], range(1, 11))
            },
            {
                "id": "Studio 2", 
                "name": "Studio 2", 
                "capacity": 50, 
                "seats": generate_seats(['A', 'B', 'C', 'D', 'E'], range(1, 11))
            },
            {
                "id": "VIP Studio", 
                "name": "VIP Studio", 
                "capacity": 20, 
                "seats": generate_seats(['A', 'B'], range(1, 11))
            }
        ]
        for s in studios_data:
            studios_table.put_item(Item=s)
        print("Studios seeded with layouts.")
    else:
        print("Studios table already has data, skipping seed.")

def init_sqs():
    sqs = boto3.client("sqs", **AWS_CONFIG)
    try:
        response = sqs.create_queue(QueueName='booking-notifications')
        print(f"Queue created: {response['QueueUrl']}")
    except:
        print("Queue booking-notifications already exists.")

if __name__ == "__main__":
    init_s3()
    init_dynamodb()
    init_sqs()
