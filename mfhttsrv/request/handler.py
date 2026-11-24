from http import server, HTTPStatus
# httpパッケージからserverをインポート
from urllib.parse import parse_qs, urlparse
# urllib.parseパッケージからparse_qs, urlparseをインポート
from subprocess import Popen, PIPE
# pythonから任意のプログラムを実行することができるPopenをインポート
import os
# 階層作成などが含まれるパッケージをインポート
import io
import datetime
# 日付、時刻関連のパケージをインポート
import json
# pythonのデータをjson化するパッケージをインポート
import sys
from html import escape
from tempfile import NamedTemporaryFile
from uuid import uuid4
# デフォルトの例外を扱うためにインポート

class Handler(server.SimpleHTTPRequestHandler):
    """ httpリクエストを処理する """

    @property
    def datetime_fmt(self):
        """ 仕様の日時フォーマット """
        return '%Y-%m-%d %H:%M:%S.%f %Z'

    def __init__(self, *args, **kwargs):
        """ Handlerの初期化 """
        super().__init__(*args, directory = 'docroot', **kwargs)
        pass

    def do_GET(self):
        """ http リクエストのGETメソッドに応答する """
       
        # 独自の応答処理 
        res = self.handle_get()

        if not res:
            # 独自の応答処理ができない場合
            # server.SimpleHTTPRequestHandler.do_GETに処理を委譲する。
            super().do_GET()  
        pass

    pass

    def do_POST(self):
        """ http リクエストのPOSTメソッドに応答する"""
        res = self.handle_post()
        if not res:
            self.send_error(HTTPStatus.NOT_IMPLEMENTED, 
                "Can not handle your request.")
        pass

    def handle_get(self):
        """独自の応答処理を行う。リクエストが処理できない場合はFalseを返却 """
        result = False
        
        parse_res = urlparse(self.path)
        if '/custom-msg' == parse_res.path:
            result = self.handle_get_custom_message(parse_res.query)
        elif '/server-time' == parse_res.path:
            result = self.handle_get_server_time(parse_res.query)
        elif '/todo' == parse_res.path:
            result = self.handle_get_todo_list()
        return result
    def handle_get_custom_message(self, query):
        """ custom-msgのGETメソッド処理"""
        qparams = parse_qs(query)

        request_time = None
        if 'request-time' in qparams:
           request_times = qparams['request-time'] 
           if request_times:
               request_time = request_times[0]
        # カスタムメッセージ処理に委譲
        result = self.handle_custom_message(request_time)
        return result

    def handle_get_server_time(self, query):
        """ server-timeのGETメソッド処理"""
        qparams = parse_qs(query)

        request_time = None
        if 'request-time' in qparams:
           request_times = qparams['request-time'] 
           if request_times:
               request_time = request_times[0]
        result = self.handle_server_time(request_time) 
        return result
 
    def handle_custom_message(self, request_time):
        """ カスタムメッセージ処理 """
        # タイムゾーンが付与されたdatetimeオブジェクトを取得
        cur_datetime = datetime.datetime.now().astimezone()
        req_time = None
        if request_time:
            try:
                req_time = datetime.datetime.fromisoformat(request_time)
                req_time = req_time.astimezone()
            except: 
                req_time = cur_datetime
        else:
            req_time = cur_datetime
                
        date_time = cur_datetime.strftime(self.datetime_fmt) 
        req_time = req_time.strftime(self.datetime_fmt)

        # assets/content-mng.txtのdocoroot相対のファイルシステムパスにする。  
        custom_msg_path = self.translate_path('assets/custom-msg.txt') 
        # メモリ上に文字列データを書き込むファイルシステムオブジェクトを作成
        content_str_stream = io.StringIO()

        # custom-msg.txtファイルを開き、ファイルシステムオブジェクトを得る
        # ファイルはutf-8で保存しているので、utf-8の変換をして読み取る。
        with open(custom_msg_path, encoding='utf_8') as fp:
            # custom-msg.txtファイルの内容をcontent_str_streamにコピー
            self.copyfile(fp, content_str_stream)
        # io.StringIOオブジェクトが保持しているデータを文字列として取り出す 
        temp_str = content_str_stream.getvalue()
        # {date_time}、{req_time}を日時に置き換える
        content_str = temp_str.format(date_time=date_time, req_time=req_time)
        result = True

        # strデータからbyteデータへ変換
        content = content_str.encode('UTF-8') 
        # 正常に処理が完了したことの応答をブラウザに返却
        self.send_response(200)
        # ブラウザに返却するhtmlファイルの情報を設定
        # データはUTF-8
        self.send_header("Content-type", "text/html; charset=UTF-8")
        # データの長さ contentsの長さ
        self.send_header("Content-Length", str(len(content)))
        # ブラウザに返却するhtmlファイルの情報の設定完了
        self.end_headers()

        # htmlデータ本文
        # byteデータとして書き込み
        self.wfile.write(content)
        return result 

    def handle_server_time(self, request_time):
        """ サーバ日時をjson形式としてレスポンスを作成"""
        cur_datetime = datetime.datetime.now().astimezone()
        req_time = None
        if request_time:
            try:
                req_time = datetime.datetime.fromisoformat(request_time)
                req_time = req_time.astimezone()
            except: 
                req_time = cur_datetime
        else:
            req_time = cur_datetime
        date_time = cur_datetime.strftime(self.datetime_fmt) 
        req_time = req_time.strftime(self.datetime_fmt)
        json_obj = {
            'server-time': date_time,
            'request-time': req_time
        }
        content_str = json.JSONEncoder().encode(json_obj)
        
        result = True
        # strデータからbyteデータへ変換
        content = content_str.encode('UTF-8') 
        # 正常に処理が完了したことの応答をブラウザに返却
        self.send_response(200)
        # ブラウザに返却するhtmlファイルの情報を設定
        # データはUTF-8
        self.send_header("Content-type", "application/json; charset=UTF-8")
        # データの長さ contentsの長さ
        self.send_header("Content-Length", str(len(content)))
        # ブラウザに返却するhtmlファイルの情報の設定完了
        self.end_headers()

        # htmlデータ本文
        # byteデータとして書き込み
        self.wfile.write(content)

        return result 
    def convert_to_html_todo_list(self, todo_list):
        """TODOリストを受理日時、UUIDの順に並べてHTMLに変換する。"""
        sorted_items = sorted(
            todo_list.items(), key=lambda entry: (entry[1][1], entry[0])
        )
        todo_list_html = []
        for item_id, (text, received_at) in sorted_items:
            html_item = f"""
                <li>
                    <label>
                        <input type="checkbox" name="done-item"
                            value="{escape(item_id)}"
                            data-date="{escape(received_at)}" />{escape(text)}
                    </label>
                </li>
            """
            todo_list_html.append(html_item)
        list_contents = "\n".join(todo_list_html)
        return f"<ul>{list_contents}</ul>"

    def create_todo_list_page(self, new_item=None, done_items=None):
        """TODOリストを更新し、HTMLページを作成する。"""
        todo_list = self.update_todo_list(new_item, done_items)
        todo_list_html = self.convert_to_html_todo_list(todo_list)
        todo_tmpl_path = self.translate_path('assets/todo-tmpl.html')
        with open(todo_tmpl_path, encoding='UTF-8') as fp:
            template_str = fp.read()
        return template_str.format(todo_list_html=todo_list_html)

    def create_todo_list_json(self, new_item=None, done_items=None):
        """TODOリストを更新し、JSONに変換する。"""
        todo_list = self.update_todo_list(new_item, done_items)
        return json.dumps(todo_list, ensure_ascii=False)

    def update_todo_list(self, new_item, done_items=None):
        """保存済みのTODOリストを読み込み、変更があれば保存する。"""
        received_at = datetime.datetime.now(datetime.timezone.utc)
        todo_path = self.translate_path('user-data/todo-list-01.json')
        try:
            with open(todo_path, encoding='UTF-8') as fp:
                todo_list = json.load(fp)
        except FileNotFoundError:
            todo_list = {}

        changed = False
        for item_id in done_items or ():
            if item_id in todo_list:
                del todo_list[item_id]
                changed = True

        text = new_item.strip() if new_item else ''
        if text:
            # 小数秒をミリ秒までにそろえ、タイムゾーンを明示する。
            date_text = received_at.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3] + ' UTC'
            todo_list[str(uuid4())] = [text, date_text]
            changed = True

        if changed:
            user_data_dir = os.path.dirname(todo_path)
            os.makedirs(user_data_dir, exist_ok=True)
            # 書き込みが終わってから、保存済みのファイルを置き換える。
            fp = NamedTemporaryFile(
                mode='w', encoding='UTF-8', dir=user_data_dir, delete=False
            )
            try:
                with fp:
                    json.dump(todo_list, fp, ensure_ascii=False)
                os.replace(fp.name, todo_path)
            finally:
                if os.path.exists(fp.name):
                    os.unlink(fp.name)

        return todo_list

    def handle_get_todo_list(self):
        """ GETメソッド todo処理"""
        content_type = self.headers.get('Accept') 
        if 'application/json' != content_type:
            # ページデータを作成
            page = self.create_todo_list_page()
            
            # ページをクライアント(ブラウザ)に返却
            result = self.response_todo_list_page(page)
        else:
            json_str = self.create_todo_list_json()     
            result = self.response_general_json(json_str)
        return result 

    def handle_post_todo_list(self):
        """ POSTメソッドのcomment処理 """
        result = True
    
        # リクエストにある内容のサイズを取得
        content_len = int(self.headers['Content-Length'])
        # 内容サイズ分だけ、データを取得(byte)
        body_byte = self.rfile.read(content_len)
        # UTF-8として文字列(str)に変換
        body_str = body_byte.decode('UTF-8')
        # body_strを解析(パース)して、dictionary形式のデータに変換
        # 処理を簡単にするため
        request_param = parse_qs(body_str)
        # request_paramのnew-itemにページで入力したコメントが格納されている
        new_items = None
        if 'new-item' in request_param:
            new_items = request_param['new-item']
        new_item = None
        if new_items:
            # パースしたnew_itemは、listの形式になっている。
            # name=value&name=value1のような形式でデータ送られてくる
            # 可能性があるため
            # 一つ目の値を新規TODOとする。
            # フォームでは新規TODOは1つしか送信されない
            new_item = new_items[0] 

        done_items = request_param.get('done-item')

        # ページデータを作成
        content_type = self.headers.get('Accept') 
        if 'application/json' != content_type:
            page = self.create_todo_list_page(new_item, done_items)
            
            # ページをクライアント(ブラウザ)に返却
            result = self.response_todo_list_page(page)
        else:
            json_str = self.create_todo_list_json(new_item, done_items)
            result = self.response_general_json(json_str)
        return result 
        
    def response_todo_list_page(self, page):
        """ TODOリストページをクライアント(ブラウザ)に返却 """
        result = self.response_general_html_page(page)
        return result


    def response_general_html_page(self, page_data):
        """ 一般的なページをブラウザに返却""" 
        result = True
        # strデータからbyteデータへ変換
        content = page_data.encode('UTF-8') 
        # 正常に処理が完了したことの応答をブラウザに返却
        self.send_response(200)
        # ブラウザに返却するhtmlファイルの情報を設定
        # データはUTF-8
        self.send_header("Content-type", "text/html; charset=UTF-8")
        # データの長さ contentの長さ
        self.send_header("Content-Length", str(len(content)))
        # ブラウザに返却するhtmlファイルの情報の設定完了
        self.end_headers()

        # htmlデータ本文
        # byteデータとして書き込み
        self.wfile.write(content)
        return result
    def response_general_json(self, content_str):
        """ 一般的なjson文字列をブラウザに返却"""
        content = content_str.encode('UTF-8') 
        # 正常に処理が完了したことの応答をブラウザに返却
        self.send_response(200)
        # ブラウザに返却するjsonの情報を設定
        # データはUTF-8
        self.send_header("Content-type", "application/json; charset=UTF-8")
        # データの長さ contentsの長さ
        self.send_header("Content-Length", str(len(content)))
        # ブラウザに返却するhtmlファイルの情報の設定完了
        self.end_headers()

        # jsonデータ本文
        # byteデータとして書き込み
        self.wfile.write(content)
        return True
 
    def handle_post(self):
        """ 独自のPOST処理 """ 
        result = False 
        if '/todo' == self.path:
            result = self.handle_post_todo_list()
         
        return result
# vi: se ts=4 sw=4 et:
