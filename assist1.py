# همچنین برای فیلتر امنیتی سریع، روی دپارتمان هم ایندکس می‌سازیم
        self.client.create_payload_index(
            collection_name=collection_name,
            field_name="access_departments",
            field_schema=models.PayloadSchemaType.KEYWORD