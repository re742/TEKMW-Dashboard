# Database Configuration
DB_DRIVER = 'org.h2.Driver'
DB_URL = "jdbc:h2:tcp://localhost/~/test"
DB_USER = 'sa'
DB_PASSWORD = ''
DB_JAR = r"C:\pythonProgram\tek\h2-2.3.232.jar"
TABLE_NAME = 'TEKMW_Registered_users_test'
UPLOADS_TABLE_NAME = 'upload_files_test'

DB_CONFIG = {
    'driver': DB_DRIVER,
    'url': DB_URL,
    'username': DB_USER,   
    'password': DB_PASSWORD,
    'jar': DB_JAR
}


# Email Configuration
EMAIL_ADDRESS = 'revathikolusu2912@gmail.com'
EMAIL_PASSWORD = 'dwjx pwiy ovqg quup'
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587

# Dropbox Configuration
# DROPBOX_ACCESS_TOKEN='sl.u.AF6ONuBjO2VXlWawy5Sk6P9JO3gk_5OK-4n76LKMmOaM3yFn2a9pjP-NRzASO5F92EpFCr5c1wbQe8UZSKtEMcPbBChgEnusIxMKh4_T44165MEOjPExZwR6sOQLLkzXcF33lcdA-6e34-_w_HVt9MC6wEIwK3-ZsmtnL4uGpiRS5MHcAj27YkFUZzUczDjR1s60gE3puw-_nL4hij65TWwnAs3HEvQB_ieQI3gYcOuJaK3jSSjSeuMa1zImxNo36jM6eRSjdjLCDuws440cmha91EV2Az3H-2p5jqwiRGK4X1NTlA6iC-4E6Nk3EcESrXptN-kSI87Djj_t0stImL1vn9hxZyaL0v6N-1apHUrh1A29cNeLmdiwbRrbSLwXc047ANNkOuyYUs2W6HkGUoeezEhaiy8h-dCHH_GNfXP4yADomYEN-Ac_GmCmWkHaF_OLNYqrJeoqeMRIirHSVRE06Sd8aM87jyUJpAqW1mxLZ5X_dOterA-nkP-IqQRO0_F-NZ0_06vDtAcZ3ZP5Go6SyGUN5pk2eH9KGAzDhQRPnGRBCNdj30XIf2wEA_qSCzZ6IJgzSSzBLJb0x0V-QyW12z632nPwxlk6YM72kmUwuOuVhq7PcZecU3lOQMcSlfF8s-cfBVjmU3Wjoi7lDQOiYJrDGTKB8b4Sp0vF9AxIMf5jEZeoaUFjsJLxgAPYBKi9S654I5XhQTC5SU3EHsREGTdsZiQXNI4yQqxVHGa7JgB-juuJmvIW79kfoujjk3Ub4FxzucmbPcH7yiFbqZVxMBLhtbqyKTfcDTk5Jd9jDUewW0e6aQNbIs0rk8L7RhsA0piz-clxFQr-uvB1hisUwqa3ZwiM-quOc_Sr4DTIRNy-Lfg9ULmyJKIHxz9dzrlCkAzw0NxPk-gOykRgDnA96RMFoxJhSLGiaWl7Y0eWZfA7cH9CG9CFj02Pq3vDk8b7F6nsEar6peeXIEYPHneaAKqEW8hN4T-wledgazr2iIjs9nOhVR0GWWw528cW-g2e8HDyyZHYy9BJNQfmWGjyuSXjHH3amqlbeiIJKXWlhvIONoWWtfJRDBpADFt17H8e7hA3SVM_u8O5QsEbvnlxd2Qe6xpTLD-EmeyAoSon08UREV8w-EmOn1COansTrCF1j5xrChXGMMQPvn72H47jsL3eTO0NK01ym_b5jSf38_8sfdDi_y24kCFv0TT3CxSiT4J26TNR_h7EEU-fFCn7nwpyRQMVu0UTde7cMw7DIE2Pf42yO6wv45Jz8483Y4n4lqr0wQhlBCj50N1_dol2d9oovg5ZIjU9thPpIoaGcADUd3ktiQ1qeb2N-EcbsGkH9fZJqxnlyQNgLwIKPRXgMsCe4pTo8moGqRDdxAlVU6Y9jLrrJ4OnQhAR9dpciryXAyYkXIOlqLO6iz5w9czvlz8mqcMNXgglC9c38Qu07w'
DROPBOX_UPLOAD_FOLDER='/tek'
DROPBOX_CLIENT_ID = 'tlx1ozfr7k8c468'
DROPBOX_CLIENT_SECRET = 'khtpuogzyirf6dq'
DROPBOX_REFRESH_TOKEN = '7AH8tLBtIb0AAAAAAAAAAZ1yZAgA8DY7H8aANYVCO-Aru4DoS0SaxpI6_Po-fCKj'



# Upload Settings
UPLOAD_FOLDER = r'C:\pythonProgram\tek\upload'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
SECRET_KEY = 'TEKMW'
MAX_UPLOADS_PER_USER = 200
ALLOWED_EXTENSIONS = {'csv', 'json', 'xml','xls', 'xlsx'}

DEBUG = True


