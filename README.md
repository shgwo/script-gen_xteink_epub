# gen_xteink_epub
EPUBファイルを処理するPythonスクリプト（REQ_rev2.md仕様）

## 機能
1. EPUBファイルからルビタグ（<ruby>, <rb>, <rt>, <rp>）を除去
2. すべての<p>タグを以下のように変換（REQ_rev2.md）：
   - `<p *>` → `<span *>`（属性を保持）
   - タグ内の先頭に`"　"`（全角スペース1文字）を挿入
   - 最後尾に`<br/>`タグを挿入（既に`<br/>`を含む場合は追加しない）
   - 変換後: `<span *>　[元のテキスト]<br/></span>`

## 必要条件

| Pythonパッケージ |
| -- |
| beautifulsoup4 |
| lxml |

Arch Linuxの場合：

    sudo pacman -S python-beautifulsoup4
    sudo pacman -S python-lxml

## 実行方法
対象のEPUBファイル（例: ./hogehoge.epub）があるディレクトリで：

    python ./gen_xteink_epub.py hogehoge.epub

スクリプトは以下を出力します：

    完了: hogehoge_x4.epub

出力ファイル名を指定する場合：

    python ./gen_xteink_epub.py hogehoge.epub -o output.epub

## 現在のディレクトリ内の全ファイルを処理
run_all.shスクリプトを実行：

    chmod +x run_all.sh
    ./run_all.sh

注意：run_all.shは`*.epub`ファイルを検索し、`gen_xteink_epub.py`を実行します。

## 実装詳細
- `process_epub_content()`: メイン処理関数。EPUBを展開し、HTMLファイルを処理して再梱包
- `remove_ruby_tags()`: ルビタグを削除する関数
- `convert_p_to_span()`: <p>タグを<span>タグに変換する関数（REQ_rev2.md仕様）
- HTMLパーサーとして`html.parser`を使用

## テスト
テストスクリプトは`test/`ディレクトリに配置されています：
- `test_integration.py`: 統合テスト（test.epubを使用）
- `test_p_conversion.py`: <p>タグ変換の単体テスト
- `test_edge_cases.py`: エッジケースのテスト
- `test_html_parser.py`: HTMLパーサーのテスト
- `debug_test.py`: デバッグ用テスト

テストの実行：
```bash
python test/test_integration.py
```
    
