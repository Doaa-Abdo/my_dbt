#!/usr/bin/env python3
"""
Setup script to initialize the dbt project on any machine.
This script will:
1. Install required dependencies
2. Create the DuckDB database with sample data
3. Verify the setup works
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages from requirements.txt"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Requirements installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install requirements: {e}")
        return False
    return True

def create_database():
    """Create DuckDB database with sample data"""
    print("Creating DuckDB database...")
    try:
        import duckdb
        import requests
        import pandas as pd
        
        # Extract data from API
        url_product = 'https://api.escuelajs.co/api/v1/products'
        res = requests.get(url_product)
        
        if res.status_code != 200:
            raise ValueError('Cannot reach API')
        
        data = res.json()
        
        # Process data
        ids, titles, prices, category_id = [], [], [], []
        for i in data:
            ids.append(i['id'])
            titles.append(i['title'])
            prices.append(i['price'])
            category_id.append(i['category']['id'])
        
        df = pd.DataFrame({
            'product_id': ids, 
            'product_title': titles,
            'product_price': prices, 
            'category_id': category_id
        })
        
        # Create database
        db_path = os.path.join(os.getcwd(), 'dev.duckdb')
        conn = duckdb.connect(db_path)
        conn.register('user_df', df)
        conn.execute('DROP TABLE IF EXISTS users')
        conn.execute('CREATE TABLE users AS SELECT * FROM user_df')
        
        # Verify table creation
        result = conn.execute('SELECT COUNT(*) FROM users').fetchone()
        conn.close()
        
        print(f"✓ Database created successfully with {result[0]} records")
        return True
        
    except Exception as e:
        print(f"✗ Failed to create database: {e}")
        return False

def verify_dbt():
    """Verify dbt can run successfully"""
    print("Verifying dbt setup...")
    try:
        # Check if dbt is installed
        result = subprocess.run(['dbt', '--version'], capture_output=True, text=True)
        if result.returncode != 0:
            print("✗ dbt is not installed or not in PATH")
            return False
        
        # Try to run dbt
        result = subprocess.run(['dbt', 'run', '--profiles-dir', '.'], 
                              capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✓ dbt run completed successfully")
            return True
        else:
            print(f"✗ dbt run failed: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"✗ Failed to verify dbt: {e}")
        return False

def main():
    """Main setup function"""
    print("=== DBT Project Setup ===")
    print(f"Working directory: {os.getcwd()}")
    
    # Step 1: Install requirements
    if not install_requirements():
        sys.exit(1)
    
    # Step 2: Create database
    if not create_database():
        sys.exit(1)
    
    # Step 3: Verify dbt
    if not verify_dbt():
        print("\nSetup completed but dbt verification failed.")
        print("You may need to:")
        print("1. Ensure dbt is installed: pip install dbt-core dbt-duckdb")
        print("2. Check your virtual environment is activated")
        print("3. Run 'dbt run --profiles-dir .' manually")
        sys.exit(1)
    
    print("\n🎉 Setup completed successfully!")
    print("You can now run: dbt run --profiles-dir .")

if __name__ == "__main__":
    main()
