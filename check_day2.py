from pathlib import Path
from tempfile import TemporaryDirectory

import reporting
import storage


def main():
    test_root = (
        Path(__file__).resolve().parent
        / "practice_day2"
    )

    test_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    with TemporaryDirectory(dir=test_root) as directory:
        root = Path(directory)

        report_path = (
            root
            / "nested"
            / "documents.txt"
        )

        # 1. 尚未创建文件。
        assert storage.load_text(report_path) is None

        documents = [
            {
                "id": 1,
                "title": "Python 入门",
                "tags": ["python", "基础"],
            }
        ]

        first_report = reporting.build_document_report(
            documents,
        )

        # 2. 保存时自动创建缺失的父目录。
        storage.save_text(
            report_path,
            first_report,
        )

        assert report_path.is_file()

        # 3. 中文内容读取后与写入前一致。
        assert storage.load_text(
            report_path
        ) == first_report

        # 4. 修改内存数据，不会自动更新磁盘文件。
        documents.append(
            {
                "id": 2,
                "title": "待整理笔记",
                "tags": [],
            }
        )

        assert storage.load_text(
            report_path
        ) == first_report

        # 5. 再次导出后，覆盖为新报告。
        second_report = reporting.build_document_report(
            documents,
        )

        storage.save_text(
            report_path,
            second_report,
        )

        loaded = storage.load_text(report_path)

        assert loaded == second_report
        assert loaded.count("文档清单") == 1
        assert "待整理笔记" in loaded
        assert "无标签" in loaded

        # 6. 空文件与不存在的文件不同。
        storage.save_text(report_path, "")

        assert storage.load_text(report_path) == ""

        # 7. 空文档列表也能生成和保存报告。
        empty_report = reporting.build_document_report([])

        storage.save_text(
            report_path,
            empty_report,
        )

        assert storage.load_text(
            report_path
        ) == empty_report

        assert "文档总数：0" in empty_report
        assert "暂无文档。" in empty_report

    print("第二周第 2 天：全部自检通过。")


if __name__ == "__main__":
    main()