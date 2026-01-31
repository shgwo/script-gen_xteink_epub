#!/usr/bin/env python3
"""html.parserを使用したテスト"""

from bs4 import BeautifulSoup

def convert_p_tags(soup):
    """
    EPUB本文内のすべての<p>タグを変換する
    <p *> → "　"（全角スペース1文字）
    </p> → <br/>
    変換後: "　"[元のテキスト]<br/>
    """
    # find_allの結果をリストにコピーして、変更中にコレクションが変更されないようにする
    for p_tag in list(soup.find_all('p')):
        # タグの内容を保持（子要素を含む）
        content = p_tag.decode_contents()
        # 新しい要素を作成：全角スペース + 元の内容 + <br/>
        new_content = f"　{content}<br/>"
        # タグを置換（元のsoupと同じパーサーを使用）
        p_tag.replace_with(BeautifulSoup(new_content, soup.builder.NAME))
    
    return soup

# テスト - html.parserを使用
print("=== html.parserを使用 ===")
html5 = '<p>最初</p><p>二番目</p>'
soup5 = BeautifulSoup(html5, 'html.parser')
print(f"入力: {html5}")
print(f"パース後: {soup5}")
result5 = convert_p_tags(soup5)
print(f"最終出力: {str(result5)}")
print()

# 完全なHTMLドキュメントでのテスト
print("=== 完全なHTMLドキュメント ===")
full_html = '''<!DOCTYPE html>
<html>
<head><title>Test</title></head>
<body>
<p class="first">最初の段落</p>
<div><p id="second">二番目の段落</p></div>
<p>三番目<span>ネスト</span>です</p>
</body>
</html>'''
soup_full = BeautifulSoup(full_html, 'html.parser')
result_full = convert_p_tags(soup_full)
print(f"変換後:\n{result_full.prettify()}")
print()

# XMLパーサーとの比較
print("=== xmlパーサーを使用（比較）===")
# XMLパーサーでは完全なXMLドキュメントが必要
xml_doc = '''<?xml version="1.0" encoding="UTF-8"?>
<root>
<p>最初</p>
<p>二番目</p>
</root>'''
soup_xml = BeautifulSoup(xml_doc, 'xml')
result_xml = convert_p_tags(soup_xml)
print(f"XML変換後:\n{result_xml}")