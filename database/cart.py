from database.db import DatabaseConfig

class Cart:
    def __init__(self,db:DatabaseConfig):
        self.db = db

    async def add_to_cart(self, user_id: int, product_id: int, quantity=1) -> bool:
        try:
            async with self.db.pool.acquire() as conn:
                existing = await conn.fetchrow("""
                    SELECT id, quantity FROM cart
                    WHERE user_id = $1 AND product_id = $2
                """, user_id, product_id)

                if existing:
                    await conn.execute("""
                        UPDATE cart
                        SET quantity = quantity + $1
                        WHERE id = $2
                    """, quantity, existing['id'])
                else:
                    await conn.execute("""
                        INSERT INTO cart(user_id, product_id, quantity)
                        VALUES($1,$2,$3)
                    """, user_id, product_id, quantity)

            return True
        except Exception as e:
            print('Error from add_to_cart', e)
            return False


    async def get_user_cart(self, user_id):
        try:
            async with self.db.pool.acquire() as conn:
                cart_items = await conn.fetch("""
            SELECT c.id, c.quantity, p.title, p.price 
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = $1
        """,user_id)
                return [dict(item) for item in cart_items]
            
        except Exception as e:
            print('Error from get_user_cart',e)
            return []