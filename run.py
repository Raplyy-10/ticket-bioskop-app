from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    # When running locally, ensure LocalStack is up
    app.run(debug=True, host='0.0.0.0', port=5000)
