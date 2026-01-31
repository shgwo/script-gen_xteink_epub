import zipfile
import os
import shutil
import argparse
from bs4 import BeautifulSoup

def remove_ruby_tags(soup):
    """
    ルビタグを削除する
    <ruby>, <rb>, <rt>, <rp>タグを処理
    """
    for rt in soup.find_all(['rt', 'rp']):
        rt.decompose()
        
    for wrapper in soup.find_all(['ruby', 'rb']):
        wrapper.unwrap()
    
    return soup

def convert_p_to_span(soup):
    """
    EPUB本文内のすべての<p>タグを<span>タグに変換する
    <p *> → <span *>（属性を保持）
    タグ内の先頭に全角スペースを挿入（既にある場合は削除してから追加）
    最後尾に<br/>タグを挿入（既に<br/>がある場合は追加しない）
    """
    # find_allの結果をリストにコピーして、変更中にコレクションが変更されないようにする
    for p_tag in list(soup.find_all('p')):
        # 属性を保持した<span>タグを作成
        span_tag = soup.new_tag('span')
        for attr, value in p_tag.attrs.items():
            span_tag[attr] = value
        
        # タグの内容を取得
        content = p_tag.decode_contents()
        content_str = str(content)
        
        # ネストされたタグ内の先頭スペースも考慮する
        # すべてのテキストノードを取得して、先頭の全角スペースをチェック
        all_text = p_tag.get_text()
        
        # 先頭の全角スペースを削除（仕様：処理前に文章先頭の空白を削除）
        # 複数の全角スペースがある場合も全て削除
        text_without_leading_spaces = all_text.lstrip('　')
        
        # もし先頭スペースを削除したら、元のHTMLからも削除する必要がある
        # 最初のテキストノードを見つけて、その先頭の全角スペースを削除
        for child in p_tag.children:
            if isinstance(child, str):
                # テキストノードの場合
                stripped = child.lstrip('　')
                if stripped != child:
                    # 全角スペースを削除
                    child.replace_with(stripped)
                # 最初のテキストノードのみ処理（先頭スペースはここにある）
                break
            elif child.name and child.get_text().strip():
                # 最初の要素ノードで、テキストを含む場合
                # その要素内の最初のテキストノードを処理
                for subchild in child.descendants:
                    if isinstance(subchild, str) and subchild.strip():
                        stripped = subchild.lstrip('　')
                        if stripped != subchild:
                            subchild.replace_with(stripped)
                        break
                break
        
        # 内容を再取得（スペース削除後）
        content = p_tag.decode_contents()
        content_str = str(content)
        
        # 既に<br/>タグが含まれているかチェック（<br>, <br/>, <br />などに対応）
        has_br = '<br' in content_str
        
        # 新しい内容：全角スペース + 元の内容 + （必要なら<br/>）
        new_content = f"　{content_str}"
        if not has_br:
            new_content += "<br/>"
        
        # 新しいタグに内容を設定
        span_tag.append(BeautifulSoup(new_content, 'html.parser'))
        
        # <p>タグを<span>タグで置換
        p_tag.replace_with(span_tag)
    
    return soup

def process_epub_content(input_path, output_path):
    """
    EPUBファイルの内容を処理する（ルビ削除 + <p>タグ変換）
    """
    if not os.path.exists(input_path):
        print(f"エラー: ファイル '{input_path}' が見つかりません。")
        return

    temp_dir = "temp_epub_extract"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)

    try:
        # 1. EPUBを展開
        with zipfile.ZipFile(input_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)

        # 2. HTMLファイルを処理
        for root, _, files in os.walk(temp_dir):
            for file in files:
                if file.endswith(('.xhtml', '.html', '.htm')):
                    file_path = os.path.join(root, file)
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            soup = BeautifulSoup(f, 'html.parser')

                        # ルビタグの削除
                        soup = remove_ruby_tags(soup)
                        
                        # <p>タグを<span>タグに変換
                        soup = convert_p_to_span(soup)

                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(str(soup))
                    except Exception as e:
                        print(f"警告: ファイル '{file_path}' の処理中にエラーが発生しました: {e}")
                        continue

        # 3. EPUBを再構築（mimetypeを最初に無圧縮で格納する仕様に対応）
        with zipfile.ZipFile(output_path, 'w', compression=zipfile.ZIP_DEFLATED) as zip_out:
            # mimetypeファイルは圧縮せずに最初に入れるのがEPUBのルール
            mimetype_path = os.path.join(temp_dir, 'mimetype')
            if os.path.exists(mimetype_path):
                zip_out.write(mimetype_path, 'mimetype', compress_type=zipfile.ZIP_STORED)
            
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, temp_dir)
                    if rel_path == 'mimetype':
                        continue
                    zip_out.write(full_path, rel_path)

        print(f"完了: {output_path}")

    finally:
        # 一時ディレクトリの削除
        try:
            shutil.rmtree(temp_dir)
        except Exception as e:
            print(f"警告: 一時ディレクトリの削除中にエラーが発生しました: {e}")

def main():
    parser = argparse.ArgumentParser(description="EPUBファイルを処理します（ルビ削除 + <p>タグ変換）。")
    
    # 引数の設定
    parser.add_argument("input", help="入力するEPUBファイルのパス")
    parser.add_argument("-o", "--output", help="出力するファイルパス (省略時は 'input_x4.epub')")

    args = parser.parse_args()

    # 出力パスが指定されていない場合のデフォルト値
    input_file = args.input
    output_file = args.output if args.output else os.path.splitext(input_file)[0] + "_x4.epub"

    process_epub_content(input_file, output_file)

if __name__ == "__main__":
    main()
