from database.db import DatabaseConfig

class Product:
    def __init__(self, db:DatabaseConfig):
        self.db=db

    async def add_product(self, title, description, price, code, photo_url,):
        try:
            async with self.db.pool.acquire() as conn:
                product_id=await conn.fetchval("""
        INSERT INTO products(title, description, price, code, photo_url)
        VALUES($1, $2, $3, $4, $5)
        RETURNING id
    """,title, description, price, code, photo_url)
                return product_id
        
        except Exception as e:
            print('Error from save products',e)

    async def get_products(self):
        try:
            async with self.db.pool.acquire() as conn:
                products = await conn.fetch("""
            SELECT * FROM products 
        """)
                return products
            
        except Exception as e:
            print('Error from get products',e)

    async def get_product_by_code(self,code:int):
        try:
            async with self.db.pool.acquire() as conn:
                product = await conn.fetchrow("""
        SELECT * FROM products WHERE code = $1
    """,code)
        
        except Exception as e:
            print('Error from get product by code',e)

    