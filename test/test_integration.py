#!/usr/bin/env python3
"""
test.epubを使用した統合テスト
REQ_rev2.mdの仕様通りに処理が行われているか確認する
"""

import os
import sys
import tempfile
import shutil
import zipfile
from bs4 import BeautifulSoup

# 親ディレクトリのgen_xteink_epubをインポート
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from gen_xteink_epub import remove_ruby_tags, convert_p_to_span, process_epub_content

def test_remove_ruby_tags():
    """ルビ削除の単体テスト"""
    print("テスト: remove_ruby_tags")
    
    html_with_ruby = '''
    <div>
        <ruby>
            <rb>漢字</rb>
            <rt>かんじ</rt>
            <rp>(</rp>
            <rp>)</rp>
        </ruby>
        <ruby><rb>東京</rb><rt>とうきょう</rt></ruby>
    </div>
    '''
    
    soup = BeautifulSoup(html_with_ruby, 'html.parser')
    soup = remove_ruby_tags(soup)
    
    result = str(soup)
    assert '<rt>' not in result, "rtタグが残っています"
    assert '<rp>' not in result, "rpタグが残っています"
    assert '<ruby>' not in result, "rubyタグが残っています"
    assert '<rb>' not in result, "rbタグが残っています"
    assert '漢字' in result, "テキストが失われています"
    assert '東京' in result, "テキストが失われています"
    
    print("✓ remove_ruby_tags: 合格")

def test_convert_p_to_span():
    """<p>タグ変換の単体テスト"""
    print("テスト: convert_p_to_span")
    
    # テストケース1: 属性付き<p>タグ
    html1 = '<p class="calibre" id="test">テキスト</p>'
    soup1 = BeautifulSoup(html1, 'html.parser')
    soup1 = convert_p_to_span(soup1)
    
    result1 = str(soup1)
    assert '<span class="calibre" id="test">' in result1, "属性が保持されていません"
    assert '　テキスト<br/>' in result1, "変換が正しく行われていません"
    assert '<p>' not in result1, "pタグが残っています"
    
    # テストケース2: 既に<br/>を含む場合
    html2 = '<p>テキスト<br/>改行</p>'
    soup2 = BeautifulSoup(html2, 'html.parser')
    soup2 = convert_p_to_span(soup2)
    
    result2 = str(soup2)
    assert '　テキスト<br/>改行' in result2, "既存の<br/>が正しく処理されていません"
    # 追加の<br/>が付加されていないことを確認（文字列内の<br/>の数を数える）
    br_count = result2.count('<br')
    assert br_count == 1, f"<br/>の数が不正です: {br_count}"
    
    # テストケース3: 空タグ
    html3 = '<p></p>'
    soup3 = BeautifulSoup(html3, 'html.parser')
    soup3 = convert_p_to_span(soup3)
    
    result3 = str(soup3)
    assert '　<br/>' in result3, "空タグの変換が正しく行われていません"
    
    # テストケース4: ネストされたタグ
    html4 = '<p><strong>太字</strong>テキスト</p>'
    soup4 = BeautifulSoup(html4, 'html.parser')
    soup4 = convert_p_to_span(soup4)
    
    result4 = str(soup4)
    assert '　<strong>太字</strong>テキスト<br/>' in result4, "ネストされたタグの変換が正しく行われていません"
    
    # テストケース5: 先頭に全角スペースが既にある場合（REQ_rev2.md追加仕様）
    html5 = '<p>　既にスペースあり</p>'
    soup5 = BeautifulSoup(html5, 'html.parser')
    soup5 = convert_p_to_span(soup5)
    
    result5 = str(soup5)
    # 先頭の全角スペースが削除され、新しい全角スペースが追加される
    assert '　既にスペースあり<br/>' in result5, "先頭スペースの処理が正しく行われていません"
    # スペースが重複していないことを確認（"　　" がない）
    assert '　　' not in result5, "全角スペースが重複しています"
    
    # テストケース6: 複数の全角スペースが先頭にある場合
    html6 = '<p>　　複数スペース</p>'
    soup6 = BeautifulSoup(html6, 'html.parser')
    soup6 = convert_p_to_span(soup6)
    
    result6 = str(soup6)
    assert '　複数スペース<br/>' in result6, "複数スペースの処理が正しく行われていません"
    # 1つの全角スペースのみであることを確認
    assert result6.count('　') == 1, f"全角スペースの数が不正です: {result6.count('　')}"
    
    print("✓ convert_p_to_span: 合格")

def test_process_epub_content():
    """test.epubを使用した統合テスト"""
    print("テスト: process_epub_content (統合テスト)")
    
    test_epub = "test.epub"
    if not os.path.exists(test_epub):
        print(f"警告: {test_epub}が見つからないため、統合テストをスキップします")
        return
    
    # 一時ディレクトリでテスト
    with tempfile.TemporaryDirectory() as tmpdir:
        output_epub = os.path.join(tmpdir, "test_output.epub")
        
        # EPUBを処理
        process_epub_content(test_epub, output_epub)
        
        # 出力ファイルが存在するか確認
        assert os.path.exists(output_epub), "出力EPUBファイルが生成されていません"
        
        # EPUBを展開して内容を確認
        extract_dir = os.path.join(tmpdir, "extracted")
        os.makedirs(extract_dir)
        
        with zipfile.ZipFile(output_epub, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # HTMLファイルをチェック
        html_files = []
        for root, _, files in os.walk(extract_dir):
            for file in files:
                if file.endswith(('.html', '.xhtml', '.htm')):
                    html_files.append(os.path.join(root, file))
        
        assert len(html_files) > 0, "HTMLファイルが見つかりません"
        
        # サンプルのHTMLファイルをチェック
        sample_file = html_files[0]
        with open(sample_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 基本的なチェック
        assert '<p ' not in content, "pタグが残っています"
        assert '<rt>' not in content, "rtタグが残っています"
        assert '<rp>' not in content, "rpタグが残っています"
        assert '<ruby>' not in content, "rubyタグが残っています"
        
        print(f"✓ process_epub_content: 合格 (処理ファイル数: {len(html_files)})")

def main():
    """すべてのテストを実行"""
    print("=== REQ_rev2.md 仕様テスト開始 ===")
    
    try:
        test_remove_ruby_tags()
        test_convert_p_to_span()
        test_process_epub_content()
        
        print("\n=== すべてのテストが成功しました ===")
        return 0
    except AssertionError as e:
        print(f"\n=== テスト失敗: {e} ===")
        return 1
    except Exception as e:
        print(f"\n=== 予期せぬエラー: {e} ===")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(main())