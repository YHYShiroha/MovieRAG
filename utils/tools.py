class Tools:
    # 批量获取环境变量(.env)
    @staticmethod
    def load_api_key(*args) -> str | dict:
        from dotenv import load_dotenv
        import os
        load_dotenv(verbose=True)

        if len(args) == 1:
            return os.getenv(args[0])
        else : # 支持获取多个环境变量
            result = {}
            for key in args:
                result[key] = os.getenv(key)
            return result
    
    # 获取文件名中的扩展名，移除'.'后作为文件类型返回
    @staticmethod
    def get_file_type(filename):
        import os
        return os.path.splitext(filename)[1].lower().replace('.', '', 1)