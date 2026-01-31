#!/usr/bin/env python3
"""エッジケースのテスト"""

from bs4 import BeautifulSoup
from gen_xteink_epub import convert_p_tags

def test_edge_cases():
    """様々なエッジケースのテスト"""
    
    test_cases = [
        # (入力, 期待される出力の一部, 説明)
        ('<p>テキスト</p>', '　テキスト<br/>', '単純な<p>タグ'),
        ('<p class="test">テキスト</p>', '　テキスト<br/>', '属性付き<p>タグ'),
        ('<p>テキスト<span>ネスト</span>です</p>', '　テキスト<span>ネスト</span>です<br/>', 'ネストされたタグ'),
        ('<p></p>', '　<br/>', '空の<p>タグ'),
        ('<p>テキスト1</p><p>テキスト2</p>', '　テキスト1<br/>　テキスト2<br/>', '複数の<p>タグ'),
        ('<div><p>テキスト</p></div>', '　テキスト<br/>', '<div>内の<p>タグ'),
        ('<p>テキスト<br/>改行</p>', '　テキスト<br/>改行<br/>', '<p>内の<br/>タグ'),
        ('<p>  スペース  </p>', '　　スペース　　<br/>', '前後のスペース'),
        ('<p><strong>太字</strong>テキスト</p>', '　<strong>太字</strong>テキスト<br/>', '他のタグを含む'),
        ('<p>テキスト&エンティティ</p>', '　テキスト&エンティティ<br/>', 'HTMLエンティティ'),
    ]
    
    for i, (input_html, expected_part, description) in enumerate(test_cases, 1):
        print(f"\nテスト {i}: {description}")
        print(f"  入力: {input_html}")
        
        # 完全なHTMLドキュメントとしてパース
        full_html = f"<!DOCTYPE html><html><body>{input_html}</body></html>"
        soup = BeautifulSoup(full_html, 'html.parser')
        
        # body内の最初の要素を取得
        body_content = soup.body
        if body_content:
            # bodyの子要素に対して変換をテスト
            for child in list(body_content.children):
                if child.name == 'p':
                    # pタグを直接変換
                    test_soup = BeautifulSoup(str(child), 'html.parser')
                    p_tag = test_soup.find('p')
                    if p_tag:
                        content = p_tag.decode_contents()
                        new_content = f"　{content}<br/>"
                        p_tag.replace_with(BeautifulSoup(new_content, 'html.parser'))
                        result = str(test_soup).replace('\n', '')
                        print(f"  結果: {result}")
                        print(f"  期待: {expected_part}")
                        if expected_part in result:
                            print(f"  ✓ 成功")
                        else:
                            print(f"  ✗ 失敗")
        
        # 実際のconvert_p_tags関数でテスト
        soup2 = BeautifulSoup(full_html, 'html.parser')
        result2 = convert_p_tags(soup2)
        result_str = str(result2).replace('\n', '')
        print(f"  convert_p_tags結果: {result_str[:100]}...")
        if expected_part in result_str:
            print(f"  convert_p_tags: ✓ 成功")
        else:
            print(f"  convert_p_tags: ✗ 失敗")

if __name__ == "__main__":
    test_edge_cases()