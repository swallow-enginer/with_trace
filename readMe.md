# ①pythonのインストール
インストーラーをダウンロード
https://www.python.org/downloads/
ダウンロードしたファイルを実行して、pythonをインストール


# ②アプリパスワードの取得
Google アカウントにログイン
セキュリティ にアクセス(https://myaccount.google.com/security)
「2段階認証プロセス」を有効にする
「アプリ パスワード」欄をクリック(https://myaccount.google.com/apppasswords)
使用目的（例：メール、Windows）を選んで作成
表示された16桁のパスワードをコピーして、コードに貼り付ける

# ③const.pyの修正
・GMAIL_APP_PASSWORDに②で表示された16桁のパスワードをペイスト
・GMAIL_ADDRESSにメールアドレスを入力（エイリアスなし）
・ALIAS_START_INDEXにエイリアスの追番を入力

# ④プログラム実行
・setup.batをダブルクリック