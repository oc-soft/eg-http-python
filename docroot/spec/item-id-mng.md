# 同一文字列のTODO項目の登録と登録順番の明確化

TODOリストに以下の機能を追加する。

1. 同じ文字列のTODO項目を登録できる。
2. 登録した項目は、登録日時の昇順に並ぶ。
3. phase-06までのtodoリストデータは使用しない。

## 仕様

TODO項目は、UUID・受理日時・文面を持つ1件のデータを指す。文面は、その項目について画面に表示する文字列を指す。

<dl>
  <dt>登録日時の書式</dt>
  <dd>UTCの日時を <code>YYYY-MM-DD HH:mm:ss.SSS UTC</code> で表す。小数秒は3桁とする。</dd>
  <dt>登録日時の付与</dt>
  <dd>サーバが新規TODO項目を受理した日時</dd>
  <dt>TODO項目のID</dt>
  <dd>UUID</dd>
  <dt>IDの採番</dt>
  <dd>サーバ</dd>
</dl>

## 設計

<dl>
  <dt>更新リクエスト</dt>
  <dd><code>POST /todo</code> の本文をUTF-8の <code>application/x-www-form-urlencoded</code> で送る。</dd>
  <dt>レスポンス</dt>
  <dd><code>GET /todo</code> と <code>POST /todo</code> は、<code>Accept: application/json</code> が指定された場合にUTF-8のJSONを返す。それ以外は、TODO一覧の表示枠が空のHTMLを返す。<code>todo.js</code> はページの読み込み後に <code>GET /todo</code> で一覧をJSONとして取得し、表示枠に描画する。フォーム送信時は <code>POST /todo</code> のJSON応答に含まれる更新後の一覧で表示を更新する。</dd>
  <dt>保存先</dt>
  <dd><code>docroot/user-data/todo-list-01.json</code></dd>
  <dt>保存形式</dt>
  <dd>UTF-8のJSONオブジェクト。JSON応答と同じく、UUIDをキー、<code>[文面, 受理日時]</code> を値とする。ファイルが存在しない場合は空の一覧として扱い、全件完了時は <code>{}</code> を保存する。</dd>
</dl>

リクエストのメディアタイプとフィールド名（`new-item`、`done`）はphase-06と同じ。完了項目を指定する `done` の値は、phase-06では文面、今回の改修後はUUIDとする。JSON応答のメディアタイプは従来どおりで、データ構造は変更する。

TODO一覧は `todo.js` が受理日時の昇順に並べて表示する。受理日時が同じ項目はUUIDの文字列の昇順に並べる。JSONオブジェクト内のキーの順序は表示順に影響しない。

### クライアント-サーバのリクエスト、レスポンス

#### クライアントからサーバへのリクエスト

例では、URLエンコード前の値を示し、フィールドを区切る `&` を改行に置き換える。

```
new-item=コーヒーを購入
done=e8702cc8-7c4d-4f3e-9fe5-31cc272c8f78
done=bc7f034e-4504-4bd5-897d-5f2e63e5c9b8
```

#### クライアントからサーバへのリクエスト改修前(参考)

例では、URLエンコード前の値を示し、フィールドを区切る `&` を改行に置き換える。

```
new-item=コーヒーを購入
done=歯ブラシを購入
done=28日8:00にメール送信
```

#### サーバからクライアントへのレスポンス

以下はJSON本文の例。

```
{
  "1901fe4c-437b-41ad-99fd-a66aaea7ffec": [
    "食パン購入",
    "2026-11-23 09:17:11.987 UTC"
  ],
  "d1eb6aa1-3588-412d-8f88-e638e0c8448b": [
    "お歳暮を郵送",
    "2026-11-21 10:23:09.745 UTC"
  ] 
}
```

#### サーバからクライアントへのレスポンス改修前(参考)

以下はJSON本文の例。

```
[
  "食パン購入",
  "お歳暮を郵送"
]
```

### クライアント側の表示とhtmlデータ

#### 表示 

<div>
<iframe 
  width="300"
  height="400"
  src="item-id-mng/ui.html"></iframe>
</div>

#### htmlデータ

各TODO項目の `<label>` には、完了用のチェックボックスとTODO項目の文面（例「お米」）を含める。チェックボックスには `name="done"` を付け、`value` にUUID、`data-date` に受理日時を設定する。フォーム送信時は、チェックされた項目ごとに `done` が1つ送られる。


``` html
  <li><label><input type="checkbox" name="done"
    value="efdb9482-ce9f-4ca8-9bb2-1e29d8b61fa5"
    data-date="2026-11-23 20:35:13.144 UTC"/>お米</label></li>
  <li><label><input type="checkbox" name="done"
    value="a8345006-8d02-4c30-845e-9994032d0c8a"
    data-date="2026-12-03 10:15:02.528 UTC"/>小麦粉</label></li>
  <li><label><input type="checkbox" name="done"
    value="0b17bf8e-39c2-4d39-8fb1-12929a145561"
    data-date="2026-12-03 10:16:12.923 UTC"/>タコ</label></li>
  <li><label><input type="checkbox" name="done"
    value="a4c3674a-5fb8-4498-9174-6c720561b09d"
    data-date="2026-12-03 10:17:51.365 UTC"/>紅ショウガ</label></li>
  <li><label><input type="checkbox" name="done"
    value="e880212e-c0bc-45c4-b0bd-766547ea374d"
    data-date="2026-12-03 10:18:28.645 UTC"/>長ネギ</label></li>
  <li><label><input type="checkbox" name="done"
    value="70ff7a5e-3b4b-4432-b89a-0ad61d6478aa"
    data-date="2026-12-10 17:21:59.125 UTC"/>切手</label></li>
  <li><label><input type="checkbox" name="done"
    value="98210eea-507e-42f7-9a21-2a1ba1b098a8"
    data-date="2026-12-15 09:36:03.513 UTC"/>封筒</label></li>
  <li><label><input type="checkbox" name="done"
    value="03d89e60-d4ee-4c48-8382-4046ea39a4af"
    data-date="2026-12-18 18:37:17.928 UTC"/>電池</label></li>
```

#### 属性の意味

|No.|属性名|値|
|---|------|--|
|1. |value|TODO項目のUUID|
|2. |data-date|UTC形式のサーバ受理日時|


### リクエスト処理

`done` に指定されたUUIDに対応する項目が存在しない場合は、その値を無視する。

