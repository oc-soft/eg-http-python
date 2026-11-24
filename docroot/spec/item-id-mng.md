# 同一文字列のTODO項目の登録と登録順番の明確化

TODOリストに以下の機能を追加する。

1. 同じ文字列のTODO項目を登録できる。
2. 登録した項目は、登録日時の昇順に並ぶ。
3. phase-06までのtodoリストデータは使用しない。

## 仕様

<dl>
  <dt>登録日時の書式</dt>
  <dd>UTC</dd>
  <dt>登録日時の付与</dt>
  <dd>サーバが新規TODO項目を受理した日時</dd>
  <dt>TODO要素のID</dt>
  <dd>uuid<dd>
  <dt>IDの採番</dt>
  <dd>サーバ</dt>
</dl>

## 設計

<dl>
  <dt>クライアントからサーバへのリクエストの書式</dt>
  <dd>`application/x-www-form-urlencoded`とする。phase-06と同じ形式だが、互換はない。</dd>
  <dt>サーバからクライアントへのレスポンス書式</dt>
  <dd>`application/json`とする。phase-06と同じ形式だが、互換はない</dd>
  <dt>サーバのデータ保存パス</dt>
  <dd>`docroot/user-data/todo-list-01.json`</dd>
</dl>

### クライアント-サーバのリクエスト、レスポンス

#### クライアントからサーバへのリクエスト

以下、URLエンコードをせず、結合文字&を改行に置き換えた形式で記す。

```
new-item=コーヒーを購入
done-item=e8702cc8-7c4d-4f3e-9fe5-31cc272c8f78
done-item=bc7f034e-4504-4bd5-897d-5f2e63e5c9b8
```

#### クライアントからサーバへのリクエスト改修前(参考)

以下、URLエンコードをせず、結合文字&を改行に置き換えた形式で記す。

```
new-item=コーヒーを購入
done-item=歯ブラシを購入
done-item=28日8:00にメール送信
```

#### サーバからクライアントへのレスポンス

以下、UTF-8エンコードをしない形式で記す。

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

以下、UTF-8エンコードをしない形式で記す。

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

TODOリストに表示されるのは、TODO項目だけだが、TODO項目に関連する属性を`data-*`で保持する。


``` html
  <li><label><input type="checkbox"
    data-item-id="efdb9482-ce9f-4ca8-9bb2-1e29d8b61fa5"
    data-date="2026-11-23 20:35:13.144 UTC"/>お米</label></li>
  <li><label><input type="checkbox" 
    data-item-id="a8345006-8d02-4c30-845e-9994032d0c8a"
    data-date="2026-12-03 10:15:02.528 UTC"/>小麦粉</label></li>
  <li><label><input type="checkbox" 
    data-item-id="0b17bf8e-39c2-4d39-8fb1-12929a145561"
    data-date="2026-12-03 10:16:12.923 UTC"/>タコ</label></li>
  <li><label><input type="checkbox"
    data-item-id="a4c3674a-5fb8-4498-9174-6c720561b09d"
    data-date="2026-12-03 10:17:51.365 UTC"/>紅ショウガ</label></li>
  <li><label><input type="checkbox" 
    data-item-id="e880212e-c0bc-45c4-b0bd-766547ea374d"
    data-date="2026-12-03 10:18:28.645 UTC"/>長ネギ</label></li>
  <li><label><input type="checkbox" 
    data-item-id="70ff7a5e-3b4b-4432-b89a-0ad61d6478aa"
    data-date="2026-12-10 17:21:59.125 UTC"/>切手</label></li>
  <li><label><input type="checkbox" 
    data-item-id="98210eea-507e-42f7-9a21-2a1ba1b098a8"
    data-date="2026-12-15 09:36:03.513 UTC"/>封筒</label></li>
  <li><label><input type="checkbox"
    data-item-id="03d89e60-d4ee-4c48-8382-4046ea39a4af"
    data-date="2026-12-18 18:37:17.928 UTC"/>電池</label></li>
```

#### 属性の意味

|No.|属性名|値|
|---|------|--|
|1. |data-item-id|TODO項目のuuid|
|2. |data-date|UTC形式のサーバ受理日時|


### リクエスト処理

done-itemのuuidの要素がない場合は、エラーとせず無視する。

