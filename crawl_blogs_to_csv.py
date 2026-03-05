import csv
import requests

API_URL = "https://fit.neu.edu.vn/admin/api/blogs/{}?populate=*"
PAGE_URL = "https://fit.neu.edu.vn/blogs/{}"  # URL public của bài viết
CSV_FILE = "data/output.csv"  # file mà rag_vector_store.py đang dùng


def fetch_blog(blog_id: int):
    url = API_URL.format(blog_id)
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return None


def main():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["Text", "Origin_Link"])
        writer.writeheader()

        # TODO: chỉnh lại range theo số lượng bài thật (ví dụ 1–600)
        for blog_id in range(1, 600):
            data = fetch_blog(blog_id)
            if not data or not data.get("data"):
                continue

            attr = data["data"]["attributes"]
            slug = attr.get("slug", "")
            title = attr.get("title", "")
            content = attr.get("content", "")

            text = f"Tiêu đề: {title}\n\n{content}"
            origin_link = PAGE_URL.format(slug) if slug else ""

            writer.writerow({"Text": text, "Origin_Link": origin_link})
            print(f"Đã ghi ID {blog_id}: slug={slug}")

    print(f"\n✔ Hoàn thành! Dữ liệu đã lưu vào {CSV_FILE}")


if __name__ == "__main__":
    main()