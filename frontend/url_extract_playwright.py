from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from urllib.parse import urljoin

#STARTING_URL = "https://documentation.sas.com/doc/en/webeditorcdc/3.8/webeditorug/titlepage.htm"
STARTING_URL = "https://documentation.sas.com/doc/en/wrscdc/4.4/citug/titlepage.htm"

visited = set()
failed = set()
master_urls = set()
queue = [STARTING_URL]


def extract_links(page, base_url):
    links = set()
    anchors = page.query_selector_all("a[href]")
    print(f"    DOM <a> tags found: {len(anchors)}")

    for a in anchors:
        href = a.get_attribute("href")
        if href and "doc/en/wrscdc/4.4/citug" in href:
            full_url = urljoin(base_url, href)
            links.add(full_url)

    return links


with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    while queue:
        url = queue.pop(0)
        if url in visited:
            continue

        print(f"[CRAWLING] {url}")
        visited.add(url)
        master_urls.add(url)
        try:
            page.goto(url, wait_until="networkidle", timeout=30000)
            page.wait_for_selector(
                'a[href*="/doc/en/wrscdc/4.4/citug/"]',
                timeout=30000
            )

        except PlaywrightTimeout:
            print(f"    ⚠️ Timeout → skipping page")
            failed.add(url)
            continue

        except Exception as e:
            print(f"    ❌ Error → {e}")
            failed.add(url)
            #continue
            page.goto(url, wait_until="networkidle", timeout=30000)

        links = extract_links(page, url)
        print(f"    ↳ Extracted {len(links)} links")
        with open("debug_playwright_links.txt", "a", encoding="utf-8") as f:
            for link in links:
                if link not in visited:
                    queue.append(link)
                    f.write(link + "\n")

    browser.close()

print("\n==============================")
print(f"Total Unique URLs Collected: {len(master_urls)}")
print(f"Failed URLs: {len(failed)}")
print("==============================")

# for url in sorted(master_urls):
#     print(url)


# ==============================
# Total Unique URLs Collected: 50
# ==============================
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calbr/v_012/p1m1squy6ck093n1bfhckvvhdych.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calconfigref/v_010/n0cuu6yfru4dodn1tow3byvqq20l.htm#n1eihw2flx2wbgn1axud6lbysjvc
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calids/v_006/p0sgep5em2jdl1n1rbc9eqdim05t.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calmigration/v_017/titlepage.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calsrvpgm/v_018/p04d9diqt9cjqnn1auxc3yl1ifef.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/calsrvpgm/v_018/p059rp0q82tvpzn1hk9x26486do5.htm#n0wbsg2g8p1x2rn15e2rwocylxr7
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/evfun/v_012/n0eeqkvgy38tfln1ivk9bp58lqg1.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/evfun/v_012/n1kqv6as8i01edn1wzreuw6q3f1k.htm#n1gysjjg4sp0mxn1eo7vla8x490w
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/evfun/v_012/p19rd04uy9qnlkn10vwoajl66nxq.htm#n03007sasconfiguration0admin
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/itopswlcm/v_022/titlepage.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/webeditorug/v_057/p0urbfmbb9lkpdn15yzavxdk1lgk.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/doc/en/webeditorug/v_057/p1ui8s49rgabu4n0z3sjvr4q6v69.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0ivozv0jsbj2un1bn6c50x95lw7.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0krozfnaxek24n1fhj61y0lyu6s.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0kxc7fd8os3nbn14nrddoli75x2.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0nrbf5wqdj4d6n1j6kstbt4xydy.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0wfd9maiu7bcmn1onepwrpzxza7.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n0xptlncdh4gcon1fg5rjin1li3x.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n137dtttevjyudn1wnmyel4hj6bq.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n14ix9t6fxvxjxn1uluzxv35ddsp.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n16b8cgnx2i4z4n1qo36w3z72a4f.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n18f837w8pwiayn1utg73ca6a51m.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n18f837w8pwiayn1utg73ca6a51m.htm#n0xlnrbl2axtjin16zl331px6ha9
# https://documentation.sas.com/doc/en/webeditorag/latest/n18f837w8pwiayn1utg73ca6a51m.htm#p19j6mzq1nt7don1iezbaiqfq25u
# https://documentation.sas.com/doc/en/webeditorag/latest/n19s4fs6qfbkw7n17tnb1neqyksw.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n1czqouuchutuin1ies0up17o9jl.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/n1qixwnypmqnwnn14ok1t4hgvxjd.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p004jowc4tdofdn15t4bcbzvtdhw.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p004jowc4tdofdn15t4bcbzvtdhw.htm#n0139crv8jw7o6n1t56ifdpngmp3
# https://documentation.sas.com/doc/en/webeditorag/latest/p004jowc4tdofdn15t4bcbzvtdhw.htm#n1lgrbktccvttqn11ldpre86prnt
# https://documentation.sas.com/doc/en/webeditorag/latest/p004jowc4tdofdn15t4bcbzvtdhw.htm#p1rr6j8110yjlxn1waldbpmvjyc7
# https://documentation.sas.com/doc/en/webeditorag/latest/p006d51hqq2rdbn1et4sszod9mdy.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p061fyblu04765n1ecn3s01g6hoz.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p0asfg26xixmjvn1266j2im1epph.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p0exk3fhcylmeqn17pwo647kto1v.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p0exk3fhcylmeqn17pwo647kto1v.htm#n1gpbjcc3f521wn19hbwn7tmf1v2
# https://documentation.sas.com/doc/en/webeditorag/latest/p0exk3fhcylmeqn17pwo647kto1v.htm#p0a0fl61e2lqwpn1dc28pg2741ld
# https://documentation.sas.com/doc/en/webeditorag/latest/p0exk3fhcylmeqn17pwo647kto1v.htm#p1noo6x6j5zl33n1xtamx8ek7fhj
# https://documentation.sas.com/doc/en/webeditorag/latest/p0ymlgp64nymsqn14d65ibsgutnc.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p14ailcd9ouczan1pph34bgl84b6.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p14ailcd9ouczan1pph34bgl84b6.htm#p04o40zeugsl04n137to00cuup29
# https://documentation.sas.com/doc/en/webeditorag/latest/p14ailcd9ouczan1pph34bgl84b6.htm#p0l222bqhjpcaan1ijx9c11kz7rw
# https://documentation.sas.com/doc/en/webeditorag/latest/p1a2vn20wzwkumn1freonkz81mx5.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p1a2vn20wzwkumn1freonkz81mx5.htm#n1oqclcnuluozgn17nl003ep6iab
# https://documentation.sas.com/doc/en/webeditorag/latest/p1a2vn20wzwkumn1freonkz81mx5.htm#p0a0un02fqa2ron1d6q0r74vrdm3
# https://documentation.sas.com/doc/en/webeditorag/latest/p1a2vn20wzwkumn1freonkz81mx5.htm#p1763w6x80q5ien1lkdk09jxhvcf
# https://documentation.sas.com/doc/en/webeditorag/latest/p1a2vn20wzwkumn1freonkz81mx5.htm#p1qci2npft2y7bn15422o4wltf41
# https://documentation.sas.com/doc/en/webeditorag/latest/p1croko9cfg78vn1bsv6x390lioz.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/p1tc7ivpsuzbo6n1vcgsna4npg7u.htm
# https://documentation.sas.com/doc/en/webeditorag/latest/titlepage.htm

with open("extracted_playwright_urls.txt", "w", encoding="utf-8") as f:
    for url in sorted(master_urls):
        f.write(url + "\n")