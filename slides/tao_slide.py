"""Tạo slides/index.html từ nội dung trong file này, khung trang ở khung.html và sơ đồ ở so_do.py.

    python slides/tao_slide.py

Sửa nội dung slide ở đây, đừng sửa thẳng index.html. Kiểu dáng nằm ở style.css.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from so_do import hai_huong, quy_trinh

XIANG = 'https://doi.org/10.3389/fpls.2026.1826962'
PEI = 'https://arxiv.org/abs/1810.05552'
DLDD = 'https://doi.org/10.1016/j.displa.2026.103451'
MEND = 'https://doi.org/10.1016/j.dib.2025.111845'
INC = 'https://arxiv.org/abs/1903.12261'
SWIN = 'https://arxiv.org/abs/2103.14030'
TA = 'https://arxiv.org/abs/2103.10158'


def link(label, url):
    return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'


def speaker_notes(notes):
    """Lời thuyết trình, ẩn trên slide, hiện ở ô ghi chú và ở chế độ diễn giả.

    `notes` là danh sách khối ý, mỗi khối là danh sách câu. Mỗi câu nằm một dòng, các khối cách nhau một dòng trống.
    """
    blocks = ([b] if isinstance(b, str) else b for b in notes)
    return '  <aside class="notes">' + ''.join('<div class="blk">' + ''.join(f'<p>{x}</p>' for x in b) + '</div>' for b in blocks) + '</aside>\n'


def points(content):
    """Một câu thì giữ nguyên, nhiều ý (danh sách) thì thành gạch đầu dòng."""
    return content if isinstance(content, str) else '<ul>' + ''.join(f'<li>{x}</li>' for x in content) + '</ul>'


def slide(section, toc, title, lead, body, end, notes, rq='', cls=''):
    """Một slide nội dung: tiêu đề, câu dẫn, phần chính, câu chốt. `section` là số thứ tự mục trên thanh điều hướng, `toc` là tên ngắn ở mục lục."""
    badge = f'<span class="rq">{rq}</span>' if rq else ''
    if rq:  # slide của một câu hỏi nghiên cứu: tiêu đề là nguyên văn câu hỏi
        title = re.sub('<[^>]+>', '', dict(RQS)[rq])
    end = f'    <div class="end">{points(end)}</div>\n' if end else ''
    lead_html = f'    <div class="lead">{points(lead)}</div>\n' if lead else ''
    return f'''<section class="slide" data-sec="{section}" data-title="{toc}">
  <div class="body k{' ' + cls if cls else ''}">
    <div class="h{" long" if len(title) > 60 else ""}">{badge}{title}</div>
{lead_html}{body}
{end}  </div>
{speaker_notes(notes)}</section>

'''


COVER_PHOTOS = ('sach brightness_dark color_cast blur contrast_high contrast_low glare shadow noise lowlight lowres brightness_bright sach '
                'motion_blur brightness_dark jpeg lowlight contrast_high contrast_low glare color_cast sensor_noise blur shadow sach').split()


def cover(toc, group, body, notes):
    """Trang bìa và trang cảm ơn: nền là một lá sầu riêng ở nhiều tình trạng ảnh."""
    photos = ''.join(f'<img src="assets/img/s_{name}.jpg" alt="">' for name in COVER_PHOTOS)
    return f'''<section class="slide cover" data-title="{toc}" data-group="{group}">
  <div class="photos">{photos}</div>
  <div class="shade"></div>
{body}
{speaker_notes(notes)}</section>

'''


def tiles(items, cols, style=''):
    return (f'    <div class="tiles" style="grid-template-columns:repeat({cols},1fr);{style}">'
            + ''.join(f'<figure><img src="assets/img/{name}.jpg" alt="">{caption}</figure>' for name, caption in items) + '</div>')


def bars(rows, scale, label_width, cls=''):
    """Biểu đồ thanh ngang. Mỗi dòng là (tên, giá trị, chữ hiển thị, lớp màu); `scale` là số pixel cho một đơn vị."""
    return f'<div class="bars kb {cls}" style="grid-template-columns:{label_width}px 1fr">' + ''.join(
        f'<span>{name}</span><div class="v"><i class="{color}" style="width:{value * scale:.0f}px"></i><b>{shown}</b></div>' for name, value, shown, color in rows) + '</div>'


SLIDES = []
SLIDES.append(cover('Trang bìa', 'Mở đầu', '''  <div class="title">
    <div class="school">Trường Đại học Công nghệ Thông tin - Đại học Quốc gia TP.HCM<br><b>Đồ án môn học CS406 - Xử lý ảnh và Ứng dụng</b> &nbsp;|&nbsp; Lớp: CS406.R12</div>
    <div>
      <div class="kicker">Báo cáo cuối kỳ</div>
      <h1>Nghiên cứu ảnh hưởng của các kỹ thuật xử lý ảnh đến khả năng nhận diện bệnh trên lá sầu riêng trong điều kiện chất lượng ảnh biến đổi</h1>
    </div>
    <div class="people">
      <div>Giảng viên hướng dẫn:<br><b>ThS. Cáp Phạm Đình Thăng</b></div>
      <div>Nhóm 6:<br><b>Vũ Thị Ngọc Mai - 23520913<br>Lê Hoàng Thái - 23521416</b></div>
    </div>
  </div>''',
           [['Em chào thầy và các bạn.',
             'Nhóm em là nhóm 6, gồm Ngọc Mai và Hoàng Thái.'],
            ['Đề tài của nhóm em tìm hiểu mô hình phân loại bệnh lá sầu riêng bị ảnh hưởng thế nào khi ảnh chụp kém chất lượng.',
             'Từ đó, nhóm em so sánh hai cách khắc phục: xử lý ảnh trước khi đưa vào mô hình, hoặc huấn luyện lại chính mô hình.']]))

SLIDES.append(slide(0, 'Giới thiệu bài toán', 'Giới thiệu bài toán',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1.25fr;gap:28px;align-items:stretch">
        <div class="box"><h3>Bối cảnh</h3><ul><li>Mô hình thường được huấn luyện và đánh giá trên <b>ảnh rõ nét</b></li><li>Ảnh chụp ngoài vườn có thể bị <b>mờ, thiếu sáng, nhiễu, nén</b> nên mô hình dễ nhận diện sai</li></ul></div>
        <div class="box g"><h3>Định nghĩa bài toán</h3><ul><li><b>Đầu vào</b>: ảnh màu lá sầu riêng 224×224 (sạch hoặc đã suy giảm)</li><li><b>Đầu ra</b>: một trong 5 lớp bên dưới</li><li><b>Mục tiêu</b>: đo mức giảm khi ảnh suy giảm và so sánh các cách khắc phục</li></ul></div>
    </div>
    <div class="intro-pics">''' + tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 2, 'gap:6px 10px') + '''<div class="sep"></div><img class="lop" src="assets/img/nam_lop.jpg" alt="Năm lớp"></div>''',
           [f'{link("Quantifying the reliability gap in cross-domain plant disease classification (2026)", XIANG)}: ResNet-50 phân loại <b>21 lớp bệnh trên nhiều loại cây</b> như cà chua, ngô, khoai tây, giảm từ <b>99,73%</b> trên ảnh phòng thí nghiệm còn <b class="r">32,05%</b> trên ảnh thực địa'],
           [['Các mô hình phân loại bệnh lá thường được huấn luyện và đánh giá trên ảnh rõ nét.',
             'Nhưng ảnh chụp ngoài vườn có thể bị mờ, thiếu sáng, nhiễu hoặc bị nén, khiến dấu hiệu bệnh khó nhìn hơn và mô hình dễ đoán sai.'],
            ['Nghiên cứu “Quantifying the reliability gap in cross-domain plant disease classification” năm 2026 cho thấy rõ điều này.',
             'Nhóm tác giả huấn luyện ResNet-50 trên PlantVillage, bộ ảnh chụp có kiểm soát, rồi thử trên PlantDoc, bộ ảnh chụp ngoài thực địa.',
             'Thí nghiệm gồm 21 lớp bệnh có ở cả hai bộ, thuộc nhiều loại cây như cà chua, ngô và khoai tây.',
             'Độ chính xác giảm từ 99,73% xuống còn 32,05%.',
             'Trong khi đó, độ tin cậy trung bình vẫn khoảng 79,76%, tức mô hình sai nhiều nhưng vẫn rất tự tin.',
             'Độ tin cậy ở đây là MSP, xác suất lớn nhất mà mô hình gán cho lớp nó chọn.'],
            ['Tuy nhiên, bài báo chỉ mô tả khác biệt giữa hai bộ ảnh như màu sắc, mật độ cạnh và tỉ lệ diện tích lá, chứ không thay đổi riêng từng yếu tố để đo.',
             'Vì vậy mức giảm đó là tác động gộp của nền ảnh, ánh sáng, thiết bị chụp và chất lượng ảnh.',
             'Nhóm em tách riêng yếu tố chất lượng ảnh bằng thí nghiệm có kiểm soát.'],
            ['Cụ thể, đầu vào là một ảnh màu lá sầu riêng kích thước 224×224, có thể là ảnh sạch hoặc ảnh đã bị suy giảm.',
             'Đầu ra là một trong năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
             'Mục tiêu là đo macro F1 giảm bao nhiêu khi ảnh suy giảm, rồi so sánh các cách khắc phục.']]))

RQS = qs = [('RQ1', 'Khi chất lượng ảnh suy giảm, kết quả phân loại bệnh lá sầu riêng bị <b>ảnh hưởng ở mức độ nào</b>?'),
      ('RQ2', 'Để khắc phục ảnh hưởng đó, <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình mang lại hiệu quả cao hơn?'),
      ('RQ3', 'Trong hướng xử lý ảnh, chọn kỹ thuật <b>theo từng ảnh</b> có hiệu quả hơn dùng một kỹ thuật cho mọi ảnh không?'),
      ('RQ4', 'Các kết quả trên có còn đúng khi gặp <b>kiểu suy giảm mới</b> hoặc ảnh từ <b>nguồn khác</b> không?')]
SLIDES.append(slide(0, 'Nghiên cứu liên quan', 'Nghiên cứu liên quan',
           [f'{link("<b>DurianLSNet (2026)</b>", DLDD)}: mô hình nhẹ đạt độ chính xác <b>93,82%</b> trên tập kiểm tra của chính bộ ảnh đã dùng để huấn luyện, một ca sai được ghi nhận do <b>thiếu sáng</b>',
            f'{link("<b>ImageNet-C (2019)</b>", INC)}: <b>15 kiểu</b> suy giảm, mỗi kiểu <b>5 mức</b>, trên ảnh tự nhiên<span class="use">Mẫu thiết kế bộ ảnh suy giảm theo kiểu và mức; 4 kiểu được dùng làm kiểm tra kiểu chưa thấy</span>',
            f'{link("<b>Effects of image degradations to CNN-based image classification (2018)</b>", PEI)}: suy giảm ảnh làm giảm độ chính xác của CNN, <b>huấn luyện trên ảnh suy giảm</b> hiệu quả hơn chỉ xử lý ảnh<span class="use">Gợi ý so sánh hai hướng khắc phục: xử lý ảnh và huấn luyện lại mô hình</span>'],
           '    <div class="gap"><b>Khoảng trống:</b> các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên. Với bệnh lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, cần kiểm tra lại:<ul><li><b>Mức ảnh hưởng</b> của từng kiểu và mức suy giảm đến từng lớp bệnh</li><li><b>Hiệu quả tương đối</b> của xử lý ảnh và huấn luyện lại, so trong cùng một giao thức</li></ul></div>', '',
           [['Vậy vì sao nhóm em không làm tiếp trên PlantVillage và PlantDoc mà chuyển sang lá sầu riêng?',
             'Lý do đầu tiên là cặp dữ liệu đó thay đổi quá nhiều yếu tố cùng lúc, nên không tách được phần do chất lượng ảnh.',
             'Muốn tách riêng, nhóm em cần giữ nguyên lá và nhãn, chỉ làm suy giảm ảnh rồi đo lại.',
             'Thứ hai, DurianLDD được chụp ngay trong vườn, có cả cành và nền, nhãn do chuyên gia gán, nên gần với ảnh người trồng chụp hơn.',
             'Thứ ba, dấu hiệu bệnh trên lá sầu riêng như vết rầy chích rất nhỏ, dễ mất khi ảnh kém, và có thêm bộ Mendeley để kiểm chứng việc đổi nguồn ảnh.'],
            ['Để thiết kế thí nghiệm, nhóm em dựa trên ba nghiên cứu.',
             'Đầu tiên là DurianLSNet, một mô hình nhẹ nhận diện 5 lớp bệnh và cũng là nguồn của bộ dữ liệu chính.',
             'Mô hình đạt 93,82%, nhưng con số này đo trên tập kiểm tra tách từ chính bộ ảnh đã dùng để huấn luyện.',
             'Bài báo cũng ghi nhận một ca đoán sai do thiếu sáng, tức chất lượng ảnh đã là một vấn đề.'],
            ['Thứ hai là ImageNet-C, với 15 kiểu suy giảm, mỗi kiểu 5 mức, trên ảnh tự nhiên.',
             'Nhóm em mượn cách thiết kế theo kiểu và mức này để dựng bộ ảnh suy giảm cho lá sầu riêng.',
             'Bốn kiểu của bộ này được giữ riêng để kiểm tra trên kiểu chưa thấy.'],
            ['Thứ ba là nghiên cứu “Effects of image degradations to CNN-based image classification” năm 2018.',
             'Nghiên cứu này cho thấy huấn luyện trên ảnh suy giảm hiệu quả hơn chỉ xử lý ảnh.',
             'Từ đó nhóm em đặt hai hướng khắc phục cạnh nhau để so sánh.'],
            ['Khoảng trống là các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên.',
             'Với lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, nhóm em cần kiểm tra lại mức ảnh hưởng của từng kiểu, từng mức suy giảm đến từng lớp bệnh.',
             'Đồng thời so hai hướng khắc phục trong cùng một giao thức.']], cls='mid'))

SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           '',
           '    <div class="rq4">' + ''.join(f'<div class="rqb"><b>{a}</b><span>{b}</span></div>' for a, b in qs) + '</div>', '',
           [['Từ khoảng trống đó, nhóm em đặt ra bốn câu hỏi nghiên cứu.'],
            ['Câu thứ nhất là bước đo: khi ảnh suy giảm, kết quả phân loại bị ảnh hưởng ở mức nào.',
             'Câu thứ hai so sánh hai hướng khắc phục, xử lý ảnh hay huấn luyện lại mô hình, hướng nào hiệu quả hơn.'],
            ['Câu thứ ba đi sâu vào hướng xử lý ảnh: chọn kỹ thuật riêng cho từng ảnh có tốt hơn dùng một kỹ thuật cho mọi ảnh không.',
             'Câu thứ tư kiểm tra lại ba câu trên, xem kết luận có còn đúng khi gặp kiểu suy giảm chưa thấy, hoặc ảnh từ một nguồn khác hay không.']]))

SLIDES.append(slide(1, 'Phương pháp thực hiện', 'Phương pháp thực hiện',
           '',
           quy_trinh(),
           '',
           [['Đây là toàn bộ quy trình của đồ án, đọc từ trái sang phải.',
             'Các nhãn RQ trên sơ đồ cho biết mỗi câu hỏi được trả lời ở bước nào.'],
            ['Bắt đầu từ bộ DurianLDD với 4.437 ảnh, nhóm em gom ảnh gần trùng rồi mới chia tập, để tránh rò rỉ dữ liệu.',
             'Tiếp theo, ảnh sạch được làm suy giảm theo 14 kiểu, mỗi kiểu 3 mức, tạo thành 42 điều kiện để trả lời câu hỏi thứ nhất.'],
            ['Từ đây quy trình tách thành hai nhánh.',
             'Nhánh trên giữ nguyên mô hình, còn bộ chọn xử lý từng ảnh trước khi phân loại.',
             'Nhánh dưới huấn luyện lại mô hình với các phép biến đổi ảnh.',
             'Cả hai nhánh được đánh giá bằng macro F1 trên cùng 888 ảnh test để so sánh công bằng.'],
            ['Bước cuối kiểm chứng kết quả với kiểu suy giảm chưa thấy và với ảnh từ nguồn khác, ứng với câu hỏi thứ tư.']]))

SLIDES.append(slide(1, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           '',
           hai_huong(),
           '',
           [['Slide này nói rõ hơn hai nhánh vừa rồi.',
             'Điểm khác nhau cốt lõi là can thiệp vào ảnh hay vào mô hình.'],
            ['Hướng thứ nhất can thiệp vào ảnh.',
             'Ảnh hỏng đi qua bộ chọn, được khử nhiễu hoặc làm nét nếu cần, rồi mới đưa vào mô hình.',
             'Mô hình vẫn giữ nguyên tham số như ban đầu.'],
            ['Hướng thứ hai can thiệp vào mô hình.',
             'Ảnh huấn luyện được biến đổi để mô hình học lại, nên tham số thay đổi.',
             'Khi dự đoán, ảnh hỏng được đưa thẳng vào mô hình mà không qua bước xử lý nào.'],
            ['Hướng này có hai phương án.',
             'TrivialAugment chọn ngẫu nhiên một phép biến đổi tổng quát cho mỗi ảnh.',
             'Còn augmentation suy giảm dùng đúng 14 kiểu suy giảm của benchmark.']]))

SLIDES.append(slide(2, 'Bộ dữ liệu', 'Bộ dữ liệu',
           '',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1240px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="cap">Hình 0. Ảnh mẫu của năm lớp trong DurianLDD</div>
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ chính: {link("DurianLDD", DLDD)}</h3><ul><li>4.437 ảnh 224×224, 5 lớp</li><li>Train / val / test: 3.105 / 444 / 888</li><li>Ảnh gần trùng xếp chung một tập</li></ul></div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3><ul><li>2.474 ảnh, 6 lớp</li><li>Đã loại 121 ảnh gần trùng với bộ chính</li></ul></div>
    </div>''',
           '',
           [['Về dữ liệu, bộ chính là DurianLDD, gồm 4.437 ảnh kích thước 224×224 thuộc năm lớp như hình phía trên.',
             'Năm lớp khá cân bằng, và nhãn do chuyên gia nông nghiệp gán.'],
            ['Khi kiểm tra cách chia gốc, nhóm em phát hiện có những ảnh gần như giống hệt nhau nằm ở cả train và test.',
             'Nếu giữ nguyên thì mô hình được kiểm tra trên ảnh nó gần như đã thấy.',
             'Vì vậy nhóm em gom các ảnh gần trùng thành cụm và xếp cả cụm vào cùng một tập.',
             'Kết quả là 3.105 ảnh train, 444 ảnh validation và 888 ảnh test.'],
            ['Bộ kiểm chứng là Mendeley, chụp tại Bình Phước và Tiền Giang, chụp cận từng lá.',
             'Sau khi loại 121 ảnh gần trùng với bộ chính, bộ này còn 2.474 ảnh thuộc 6 lớp.',
             'Bộ này không dùng để huấn luyện mô hình chính, mà chỉ dùng để kiểm chứng ở cuối.']]))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(3, 'Benchmark 14 × 3', 'Benchmark: 14 kiểu suy giảm × 3 mức',
           'Ảnh sạch được biến đổi bằng phép mô phỏng có kiểm soát: <b>14 kiểu × 3 mức = 42 điều kiện</b>.',
           tiles(fam, 8, 'white-space:nowrap;gap:10px;width:100%'),
           f'Thêm <b>4 kiểu</b> từ {link("ImageNet-C", INC)}: độ sáng, nhiễu xung, mờ chuyển động và tuyết. Chỉ dùng để kiểm tra, <b>không dùng khi huấn luyện</b> (RQ4).',
           [['Để đo riêng ảnh hưởng của chất lượng ảnh, nhóm em tạo ảnh suy giảm từ chính ảnh sạch theo 14 kiểu như trên slide.',
             'Mỗi kiểu có ba mức nhẹ, vừa và nặng, tổng cộng 42 điều kiện.'],
            ['Vì lá và nhãn được giữ nguyên, phần chênh lệch macro F1 có thể quy cho chính phép biến đổi.',
             'Các mức được chọn trên validation và cố định trước khi đánh giá trên test.'],
            ['Ngoài ra nhóm em thêm 4 kiểu từ ImageNet-C là độ sáng, nhiễu xung, mờ chuyển động và tuyết.',
             'Bốn kiểu này không dùng khi huấn luyện, chỉ dùng để kiểm tra trên kiểu chưa thấy cho câu hỏi thứ tư.']]))

def frac(top, bottom):
    """Phân số viết trên dưới: tử số trên, mẫu số dưới."""
    return f'<span class="fr"><span>{top}</span><span>{bottom}</span></span>'


SLIDES.append(slide(3, 'Độ đo đánh giá', 'Độ đo đánh giá',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1fr;gap:40px;align-items:stretch">
      <div class="box"><h3>Macro F1: độ chính xác theo từng lớp bệnh</h3>
        <div class="fm">F1<sub>c</sub> = ''' + frac('2 · P<sub>c</sub> · R<sub>c</sub>', 'P<sub>c</sub> + R<sub>c</sub>') + '''<br>Macro F1 = ''' + frac('F1<sub>1</sub> + F1<sub>2</sub> + … + F1<sub>5</sub>', '5') + '''</div>
        <div class="sub">Trong đó</div>
        <ul><li><b>P<sub>c</sub></b> (precision): tỉ lệ đoán đúng lớp c</li><li><b>R<sub>c</sub></b> (recall): tỉ lệ ảnh lớp c được nhận ra</li><li><b>Ví dụ</b>: F1 = 0,97; 0,95; 0,98; 0,96; 0,94 → 0,96</li></ul></div>
      <div class="box"><h3>ECE: độ tin cậy có sát thực tế không</h3>
        <div class="fm">ECE = Σ<sub>b</sub> ''' + frac('n<sub>b</sub>', 'N') + ''' × | tỉ lệ đúng<sub>b</sub> − độ tin cậy<sub>b</sub> |</div>
        <div class="sub">Trong đó</div>
        <ul><li><b>b</b>: một trong <b>15 nhóm</b> ảnh chia theo độ tin cậy cao nhất của mô hình</li><li><b>n<sub>b</sub></b>: số ảnh của nhóm b; <b>N</b>: tổng số ảnh</li><li><b>Ví dụ</b>: 100 ảnh tin 90%, đúng 80 ảnh → lệch |0,80 − 0,90| = <b class="r">0,10</b></li></ul></div>
    </div>''',
           ['<b>Macro F1</b> (độ đo chính) càng gần 1 càng tốt; <b>ECE</b> càng gần 0 càng tốt',
            'Bổ trợ: ma trận nhầm lẫn; so sánh hai phương pháp bằng <b>bootstrap 95%</b> và <b>McNemar + Holm</b>'],
           [['Trước khi vào kết quả, em giới thiệu hai độ đo được sử dụng.'],
            ['Độ đo chính là macro F1.',
             'F1 của một lớp kết hợp precision, tức tỉ lệ đoán đúng trong số ảnh được đoán là lớp đó, và recall, tức tỉ lệ ảnh của lớp đó được nhận ra.',
             'Macro F1 lấy trung bình F1 của năm lớp với trọng số bằng nhau, nên lớp ít ảnh không bị lớp nhiều ảnh lấn át.'],
            ['Độ đo phụ là ECE, cho biết độ tin cậy mà mô hình báo có khớp với tỉ lệ đúng thực tế không.',
             'Ảnh được chia thành 15 nhóm theo độ tin cậy, rồi tính độ lệch giữa tỉ lệ đúng và độ tin cậy trong từng nhóm.',
             'Ví dụ 100 ảnh mô hình tin 90% nhưng chỉ đúng 80 ảnh thì nhóm đó lệch 0,10.'],
            ['Tóm lại, macro F1 càng gần 1 càng tốt, còn ECE càng gần 0 càng tốt.',
             'Khi so sánh hai phương pháp, nhóm em dùng thêm bootstrap 95% và kiểm định McNemar, sẽ nói ở slide sau.']]))

SLIDES.append(slide(3, 'Cấu hình huấn luyện', 'Cấu hình huấn luyện',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1fr;gap:40px;align-items:stretch">
      <div class="box"><h3>Thiết lập huấn luyện</h3><ul>
        <li>Hàm mất mát: <b>Cross-Entropy</b></li>
        <li>Bộ tối ưu: <b>AdamW</b><ul><li>Tốc độ học 2e-4</li><li>Lịch giảm tốc độ học: cosine</li><li>Weight decay 0,01</li></ul></li>
        <li>Batch size: 32</li>
        <li>Số epoch: tối đa <b>30</b><ul><li>Dừng sớm sau 7 epoch không cải thiện</li><li>Giữ epoch có macro F1 validation cao nhất</li></ul></li>
        <li>Môi trường: PyTorch, timm, GPU Tesla T4</li></ul></div>
      <div class="box g"><h3>Tiêu chí kết luận một cải thiện</h3><ul>
        <li><b>Khoảng tin cậy bootstrap 95%</b><ul><li>Lấy mẫu lại theo ảnh</li><li>Khoảng không chứa 0 → đủ căn cứ</li></ul></li>
        <li>Kiểm định <b>McNemar</b><ul><li>Dùng khi so sánh trên cùng mô hình</li><li>Hiệu chỉnh Holm cho nhiều phép so sánh</li></ul></li>
        <li>Huấn luyện lại: <b>3 seed</b><ul><li>Chênh lệch phải vượt 2,5 lần độ lệch chuẩn giữa các seed</li></ul></li></ul></div>
    </div>''',
           'Mức ảnh suy giảm và ngưỡng của bộ chọn đều <b>được cố định trước khi mở tập test</b>.',
           [['Slide này gồm thiết lập huấn luyện ở bên trái và tiêu chí kết luận ở bên phải.'],
            ['Các mô hình dùng hàm mất mát Cross-Entropy và bộ tối ưu AdamW, tốc độ học 2e-4 giảm dần theo lịch cosine.',
             'Batch size là 32, huấn luyện tối đa 30 epoch, dừng sớm nếu 7 epoch liền không cải thiện.',
             'Epoch được giữ lại là epoch có macro F1 trên validation cao nhất.'],
            ['Bên phải là cách nhóm em quyết định một phương pháp có thật sự tốt hơn hay không.',
             'Một chênh lệch nhỏ có thể chỉ do ngẫu nhiên, nên mỗi mức tăng đều đi kèm khoảng tin cậy bootstrap 95%, và chỉ đủ căn cứ khi khoảng này không chứa 0.',
             'Khi so trên cùng một mô hình, nhóm em dùng thêm kiểm định McNemar có hiệu chỉnh Holm.',
             'Với huấn luyện lại, mỗi cách chạy 3 seed, và chênh lệch phải lớn hơn 2,5 lần độ lệch chuẩn giữa các seed.'],
            ['Cuối cùng, mức ảnh suy giảm và ngưỡng của bộ chọn đều được cố định trước khi mở tập test.']]))

SLIDES.append(slide(3, 'TN1 Baseline Model', 'Thực nghiệm 1. Baseline Model',
           '',
           '''    <div class="two" style="grid-template-columns:930px 1fr;gap:30px;align-items:center">
      <table class="kt"><tr><th>Mô hình</th><th>Kiến trúc</th><th>Tham số</th><th>F1 val</th></tr>
      <tr><td>HOG + SVM</td><td>truyền thống</td><td>—</td><td>0,400</td></tr>
      <tr><td>MobileNetV3-S</td><td>CNN nhẹ</td><td>1,52 tr</td><td>0,929</td></tr>
      <tr><td>ResNet-50</td><td>CNN cổ điển</td><td>23,52 tr</td><td>0,972</td></tr>
      <tr><td>ConvNeXt-Tiny</td><td>CNN hiện đại</td><td>27,82 tr</td><td>0,978</td></tr>
      <tr class="hot"><td>''' + link('Swin-Tiny', SWIN) + '''</td><td>Transformer</td><td>27,52 tr</td><td>0,966</td></tr></table>
      <div><img class="fig" src="assets/hinh/chon_baseline.png" style="width:879px;max-width:100%;padding:6px" alt="F1 ảnh sạch và mức giảm F1 của ba mô hình, trung bình 3 seed"><div class="cap">Hình 0. Macro F1 ảnh sạch và mức giảm khi ảnh suy giảm (validation, trung bình ± độ lệch chuẩn qua 3 seed)</div></div>
    </div>''',
           ['F1 ảnh sạch của ba mạng sâu chênh <b>không quá 0,01</b>, nên xét thêm mức giảm khi ảnh suy giảm',
            '<b>Swin-Tiny</b> giảm ít nhất (0,136, so với 0,219 và 0,260) nên được chọn'],
           [['Thực nghiệm đầu tiên là chọn mô hình tham chiếu, làm nền cho mọi so sánh phía sau.',
             'Nhóm em thử năm mô hình đại diện năm nhóm kiến trúc, từ HOG kết hợp SVM đến Transformer là Swin-Tiny.'],
            ['Bảng bên trái là macro F1 trên validation.',
             'HOG kết hợp SVM và MobileNetV3 thấp hơn hẳn nên không xét tiếp.',
             'Ba mạng sâu còn lại chênh nhau không quá 0,01 trên ảnh sạch, nên nhóm em xét thêm mức giảm khi ảnh suy giảm.'],
            ['Hình bên phải là mức giảm trung bình qua 3 lần chạy.',
             'Swin-Tiny giảm 0,136, ít hơn ConvNeXt-Tiny với 0,219 và ResNet-50 với 0,260.',
             'Vì vậy Swin-Tiny được chọn làm mô hình tham chiếu cho các thực nghiệm sau.']]))

SLIDES.append(slide(3, 'TN2 Độ nhạy', 'Thực nghiệm 2. Độ nhạy với ảnh suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:960px 1fr;gap:50px;align-items:center">
      <div><img class="fig" src="assets/hinh/do_nhay.png" style="width:1011px;max-width:100%;padding:8px" alt="Bản đồ nhiệt mức giảm macro F1 theo kiểu và mức ảnh suy giảm"><div class="cap">Hình 2. Mức giảm macro F1 so với ảnh sạch theo kiểu và mức ảnh suy giảm (test)</div></div>
      <div class="col"><ul><li>Macro F1: ảnh sạch <b>0,962</b> → trung bình 42 điều kiện <b class="r">0,869</b></li><li><b>34/42</b> điều kiện giảm có ý nghĩa thống kê</li><li>Nặng nhất ở mức 3: <b class="r">nén JPEG</b> (0,375), <b class="r">mờ</b> (0,304)</li><li>Lá bị rầy chịu ảnh hưởng lớn nhất: recall còn <b class="r">9%</b> khi ảnh mờ nặng</li></ul></div>
    </div>''',
           '',
           [['Có mô hình tham chiếu rồi, thực nghiệm 2 trả lời câu hỏi thứ nhất: ảnh suy giảm làm mô hình giảm bao nhiêu.',
             'Mỗi ô trên bản đồ nhiệt là mức giảm macro F1 so với ảnh sạch, theo từng kiểu và từng mức.'],
            ['Nhìn tổng thể, macro F1 giảm từ 0,962 trên ảnh sạch xuống trung bình 0,869 trên 42 điều kiện.',
             'Trong đó 34 trên 42 điều kiện giảm có ý nghĩa thống kê.'],
            ['Mức giảm tăng dần theo mức suy giảm.',
             'Đến mức 3, nén JPEG giảm 0,375 và mờ giảm 0,304, là hai kiểu nặng nhất, trong khi tương phản thấp gần như không ảnh hưởng.'],
            ['Xét theo lớp, lá bị rầy chịu ảnh hưởng nặng nhất.',
             'Khi ảnh mờ nặng, tỉ lệ nhận đúng lớp này chỉ còn 9%, phần lớn bị đoán thành đốm Phomopsis.',
             'Có thể vì vết chích rất nhỏ nên bị xóa khi ảnh mờ.']]))

SLIDES.append(slide(3, 'TN3 Một kỹ thuật cố định', 'Thực nghiệm 3. Một kỹ thuật xử lý cho mọi ảnh',
           ['Áp dụng một kỹ thuật cho mọi ảnh: tốt nhất là gamma, chỉ tăng <b>+0,001</b>',
            'Unsharp mask mạnh làm macro F1 trung bình <b class="r">giảm 0,120</b>'],
           '''    <table class="kt" style="font-size:33px"><tr><th>Kỹ thuật</th><th>Kiểu ảnh suy giảm</th><th>Mức tăng F1</th><th>Khoảng tin cậy 95%</th></tr>
      <tr class="hot"><td>Unsharp mask</td><td>Độ phân giải thấp</td><td><b>+0,089</b></td><td>0,073 đến 0,106</td></tr>
      <tr><td>Unsharp mask</td><td>Mờ chuyển động</td><td>+0,056</td><td>0,045 đến 0,068</td></tr>
      <tr><td>Unsharp mask</td><td>Mờ</td><td>+0,038</td><td>0,027 đến 0,049</td></tr>
      <tr><td>Lọc song phương</td><td>Nhiễu cảm biến</td><td>+0,038</td><td>0,027 đến 0,048</td></tr>
      <tr><td>Lọc song phương</td><td>Nhiễu</td><td>+0,030</td><td>0,021 đến 0,039</td></tr></table>
    <div class="gray" style="margin-top:4px"><b>Unsharp mask</b>: ảnh + a·(ảnh − ảnh làm mờ Gauss) → làm rõ cạnh. <b>Lọc song phương</b>: làm mịn nhưng giữ cạnh.</div>''',
           ['Một kỹ thuật <b>có ích với kiểu này nhưng gây hại với kiểu khác</b>: unsharp mask mạnh làm F1 ảnh nhiễu giảm <b class="r">0,38</b>',
            'Do đó cần <b>chọn cách xử lý theo từng ảnh</b>'],
           [['Đã thấy mô hình giảm, câu hỏi tiếp theo là làm sao bù lại.',
             'Cách đơn giản nhất là áp dụng cùng một kỹ thuật xử lý cho mọi ảnh.',
             'Nhưng tính trung bình, kỹ thuật tốt nhất là chỉnh gamma cũng chỉ tăng 0,001, còn unsharp mask mạnh làm macro F1 giảm 0,120.'],
            ['Em giải thích nhanh hai kỹ thuật trong bảng.',
             'Unsharp mask là phép làm nét: lấy phần chênh giữa ảnh và bản làm mờ của nó, rồi cộng thêm vào ảnh để cạnh rõ hơn.',
             'Còn lọc song phương làm mịn ảnh nhưng vẫn giữ được cạnh.'],
            ['Nếu chỉ xét các cặp kỹ thuật và kiểu suy giảm hợp nhau về nguyên lý, có 5 cặp có lợi như trong bảng.',
             'Lớn nhất là unsharp mask với ảnh độ phân giải thấp, tăng 0,089.'],
            ['Vấn đề là một kỹ thuật giúp kiểu này nhưng lại hại kiểu khác.',
             'Unsharp mask mạnh giúp ảnh mờ, nhưng làm ảnh nhiễu giảm 0,38 vì khuếch đại cả nhiễu.',
             'Đó là lý do nhóm em xây dựng bộ chọn để quyết định cách xử lý cho từng ảnh, sẽ trình bày ở thực nghiệm 5.']]))

SLIDES.append(slide(3, 'TN4 Huấn luyện lại', 'Thực nghiệm 4. Huấn luyện lại với augmentation suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:1200px 1fr;gap:40px;align-items:center">
      <div><img class="fig" src="assets/hinh/theo_muc.png" style="width:1260px;max-width:100%;padding:8px" alt="Macro F1 theo mức ảnh suy giảm của bốn phương pháp thống"><div class="cap">Hình 5. Macro F1 theo mức ảnh suy giảm, trung bình 14 kiểu (test)</div></div>
      <div class="col"><div class="sub">Cách làm</div><ul><li>50% ảnh train bị làm suy giảm theo 14 kiểu</li><li>3 seed</li></ul><div class="sub">Kết quả</div><ul><li>Trung bình 42 điều kiện: <b class="r">+0,070</b></li><li>Mức 3: <b>0,950</b> so với 0,782 khi không xử lý</li></ul></div>
    </div>''',
           '',
           [['Chuyển sang hướng thứ hai, thực nghiệm 4 huấn luyện lại Swin-Tiny với ảnh suy giảm.',
             'Mỗi ảnh train có 50% khả năng bị làm suy giảm theo một trong 14 kiểu.',
             'Cấu hình giữ nguyên như baseline, chỉ khác phần augmentation, và chạy 3 seed.'],
            ['Hình bên trái là macro F1 khi mức suy giảm tăng dần, trung bình trên 14 kiểu.',
             'Trên ảnh sạch, các phương pháp gần như bằng nhau.',
             'Nhưng ở mức 3, không xử lý chỉ còn 0,782, bộ chọn 0,805, TrivialAugment 0,896, còn augmentation suy giảm vẫn giữ được 0,950.'],
            ['Tính trung bình 42 điều kiện, huấn luyện lại với ảnh suy giảm tăng macro F1 thêm 0,070.',
             'Đây là mức tăng lớn nhất trong các phương pháp.']]))

def dong(ten, f1, chenh, hot=''):
    return f'      <tr{hot}><td>{ten}</td><td>{f1}</td><td>{chenh}</td></tr>\n'


SLIDES.append(slide(3, 'TN5 Bộ chọn', 'Thực nghiệm 5. Bộ chọn xử lý ảnh theo từng ảnh',
           '',
           '''    <div class="two" style="grid-template-columns:1000px 1fr;gap:24px;align-items:center">
      <div><img class="fig" src="assets/hinh/luat_bo_chon_gk.png" style="width:994px;max-width:100%;padding:6px" alt="Vùng áp dụng của hai luật của bộ chọn">
      <div class="cap">Hình 0. Quy ước xử lý ảnh của bộ chọn</div></div>
      <div><table class="kt"><tr><th>Ablation (validation)</th><th>Macro F1</th><th>So với đầy đủ</th></tr>
''' + dong('Không xử lý', '0,861', '−0,020') + dong('<b>Bộ chọn đầy đủ</b>', '<b>0,880</b>', '—', ' class="hot"')
           + dong('Bỏ luật mờ', '0,866', '<b class="r">−0,014</b>') + dong('Bỏ luật nhiễu', '0,875', '−0,005') + dong('Bỏ điều kiện chặn', '0,875', '−0,005')
           + dong('Luôn làm nét mạnh', '0,747', '−0,133') + dong('Oracle theo kiểu suy giảm', '0,886', '+0,006') + '''    </table>
      <div class="note">Oracle: biết trước kiểu suy giảm, không áp dụng được</div></div>
    </div>''',
           ['Luật nhiễu được xét trước vì <b>làm nét ảnh nhiễu sẽ khuếch đại nhiễu</b>; <b>luật mờ</b> đóng góp nhiều nhất',
            'Trên test: <b>+0,017</b> (KTC 95%: 0,014 đến 0,020), tối đa 7 ms mỗi ảnh; chỉ kém oracle 0,006'],
           [['Quay lại hướng xử lý ảnh, thực nghiệm 5 là bộ chọn, xuất phát từ nhận xét rằng mỗi ảnh cần một cách xử lý riêng.',
             'Bộ chọn là một tập luật ngưỡng, không phải mô hình học sâu, nên không cần huấn luyện lại Swin-Tiny.'],
            ['Hình bên trái mô tả hai luật.',
             'Luật 1: nếu ảnh có mức nhiễu cao thì lọc song phương, trừ khi ảnh quá tối, vì vùng tối dễ bị nhầm là nhiễu.',
             'Luật 2: nếu ảnh bị đo là mờ thì làm nét bằng unsharp mask, trừ khi ảnh còn nhiễu.',
             'Luật nhiễu được xét trước, vì làm nét ảnh nhiễu sẽ khuếch đại nhiễu như đã thấy ở thực nghiệm 3.',
             'Các ngưỡng được chọn trên validation rồi khóa lại trước khi mở test.'],
            ['Bảng bên phải là ablation, tức bỏ lần lượt từng thành phần rồi đo lại.',
             'Bỏ luật mờ làm giảm nhiều nhất, 0,014, nên đây là thành phần quan trọng nhất.',
             'Nếu luôn làm nét mạnh cho mọi ảnh thì giảm tới 0,133, cho thấy cần chọn theo từng ảnh.',
             'Còn oracle, tức biết trước kiểu suy giảm, cũng chỉ hơn bộ chọn 0,006.'],
            ['Trên tập test, bộ chọn tăng macro F1 thêm 0,017, khoảng tin cậy từ 0,014 đến 0,020, và mất tối đa 7 mili giây mỗi ảnh.',
             'Mức tăng này có ý nghĩa thống kê, nhưng vẫn còn nhỏ.']]))

SLIDES.append(slide(3, 'TN6 Kiểu suy giảm chưa thấy', 'Thực nghiệm 6. Kiểu suy giảm chưa thấy',
           '',
           '''    <div class="two" style="grid-template-columns:740px 1fr;gap:30px;align-items:start">
      <div class="col"><ul>
        <li><b>Mục tiêu</b>: đo trên kiểu suy giảm <b>chưa thấy</b></li>
        <li>29 kiểu từ ImageNet-C và ImageNet-C-bar<ul><li>Khớp độ khó → còn 9 kiểu</li></ul></li>
        <li><b>MSD</b>: khoảng cách tới dữ liệu huấn luyện<ul><li>Ngưỡng gần/xa: <b>3,14</b></li></ul></li>
        <li><b>4 kiểu dành riêng cho test</b></li></ul>
  ''' + tiles([('u_brightness', 'Độ sáng'), ('u_impulse', 'Nhiễu xung'), ('u_motion', 'Mờ chuyển động'), ('u_snow', 'Tuyết')], 4, 'white-space:nowrap;gap:8px;width:740px;margin-top:10px') + '''</div>
      <table class="kt" ><tr><th></th><th>Độ sáng</th><th>Nhiễu xung</th><th>Mờ chuyển động</th><th>Tuyết</th><th>TB</th></tr>
      <tr><td><b>MSD</b></td><td>2,67</td><td>1,40</td><td>1,29</td><td class="r"><b>3,77</b></td><td>—</td></tr>
      <tr><td>Không xử lý</td><td>0,820</td><td>0,928</td><td>0,866</td><td>0,789</td><td>0,850</td></tr>
      <tr><td>Bộ chọn</td><td>0,820</td><td class="r">0,918</td><td><b>0,912</b></td><td>0,796</td><td>0,861</td></tr>
      <tr><td>Baseline</td><td>0,919</td><td>0,952</td><td>0,896</td><td>0,822</td><td>0,897</td></tr>
      <tr><td>TrivialAugment</td><td>0,964</td><td>0,964</td><td>0,959</td><td>0,820</td><td><b>0,927</b></td></tr>
      <tr><td>Suy giảm</td><td>0,960</td><td>0,966</td><td>0,975</td><td class="r">0,783</td><td>0,921</td></tr></table>
    </div>''',
           ['Bộ chọn chỉ có lợi rõ ở <b>mờ chuyển động</b> (+0,046), kém hơn ở nhiễu xung (−0,010)',
            'So với baseline huấn luyện lại: TrivialAugment <b>+0,030</b> (đủ căn cứ), augmentation suy giảm +0,024 (chưa đủ)',
            '<b>Tuyết</b> là kiểu khác xa nhất so với dữ liệu huấn luyện (MSD 3,77) nên khó nhất'],
           [['Đến đây các kết quả đều đo trên 14 kiểu đã dùng khi huấn luyện và khi chọn ngưỡng.',
             'Thực nghiệm 6 trả lời phần đầu câu hỏi thứ tư: với kiểu suy giảm chưa từng gặp, các phương pháp còn hiệu quả không.'],
            ['Nhóm em xuất phát từ 29 kiểu trong ImageNet-C và ImageNet-C-bar, chọn mức sao cho độ khó tương đương 14 kiểu đã thấy, còn lại 9 kiểu.',
             'Trong đó 4 kiểu được dành riêng cho test, như các ảnh bên trái.'],
            ['Để biết một kiểu gần hay xa dữ liệu huấn luyện, nhóm em dùng khoảng cách MSD, tức Minimal Sample Distance.',
             'MSD càng nhỏ thì kiểu đó càng giống những gì mô hình đã học.',
             'Với ngưỡng 3,14, mờ chuyển động và nhiễu xung là kiểu gần, còn tuyết với 3,77 là kiểu xa nhất.'],
            ['Bảng bên phải là macro F1 trên test.',
             'Bộ chọn chỉ có lợi rõ ở mờ chuyển động, tăng 0,046, nhưng lại giảm 0,010 ở nhiễu xung.',
             'Với huấn luyện lại, so với baseline 0,897, TrivialAugment tăng 0,030 và đủ căn cứ, còn augmentation suy giảm tăng 0,024 nhưng chưa đủ.',
             'Nguyên nhân chủ yếu ở tuyết, kiểu xa nhất, nơi augmentation suy giảm còn thấp hơn baseline.']]))

SLIDES.append(slide(3, 'TN7 TrivialAugment', 'Thực nghiệm 7. Augmentation tổng quát (TrivialAugment)',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 780px;gap:32px;align-items:start">
      <div class="col"><ul>
        <li><b>Câu hỏi</b>: mức tăng sau huấn luyện lại đến từ việc thấy nhiều biến đổi nói chung, hay từ việc học đúng 14 kiểu suy giảm?</li>
        <li><b>Cách làm</b>: cùng Swin-Tiny, 30 epoch, 3 seed, đo trên test<ul><li><b>Baseline</b>: lật và xoay thông thường</li><li><b>TrivialAugment</b>: mỗi ảnh một phép ngẫu nhiên, gồm cả đổi sáng, màu, tương phản</li><li><b>Augmentation suy giảm</b>: mô phỏng đúng 14 kiểu của benchmark</li><li><b>TrivialAugment hình học</b>: chỉ giữ phép biến đổi hình học, bỏ phép đổi sáng, màu (1 seed)</li></ul></li>
        <li><b>Phát hiện</b><ul><li>TrivialAugment đóng góp <b>64%</b> mức tăng: +0,045 trên +0,070</li><li>Học đúng kiểu thêm <b>+0,025</b> trên kiểu đã thấy, nhưng trên kiểu chưa thấy hai cách <b>chưa phân biệt được</b></li><li>TrivialAugment hình học <b>không hơn baseline</b> (−0,014)</li></ul></li></ul></div>
      <div><table class="kt"><tr><th>Macro F1 (test)</th><th>Kiểu đã thấy</th><th>Kiểu chưa thấy</th></tr>
      <tr><td>Baseline</td><td>0,898</td><td>0,897</td></tr>
      <tr><td>TrivialAugment</td><td>0,943</td><td><b>0,927</b></td></tr>
      <tr><td>Augmentation suy giảm</td><td><b>0,968</b></td><td>0,921</td></tr>
      <tr><td>TrivialAugment hình học *</td><td>0,884</td><td>0,866</td></tr></table>
      <div class="note">* 1 seed. Kiểu đã thấy: 14 kiểu, 42 điều kiện. Kiểu chưa thấy: 4 kiểu của TN6</div></div>
    </div>''',
           ['Lợi ích của TrivialAugment <b>không đến từ augmentation nói chung</b>: bỏ phép đổi sáng, màu thì mất',
            'Học đúng kiểu suy giảm chỉ thêm lợi thế trên <b>kiểu đã gặp</b>'],
           [['Thực nghiệm 6 để lại một điểm đáng chú ý: TrivialAugment, một augmentation tổng quát, lại tốt ngang augmentation suy giảm trên kiểu chưa thấy.',
             'Vì vậy thực nghiệm 7 hỏi: mức tăng đến từ việc thấy nhiều biến đổi nói chung, hay từ việc học đúng 14 kiểu suy giảm?'],
            ['Nhóm em so bốn cách trên cùng Swin-Tiny và cùng cấu hình.',
             'Baseline chỉ lật và xoay, TrivialAugment chọn ngẫu nhiên một phép cho mỗi ảnh, gồm cả đổi sáng, màu và tương phản, còn augmentation suy giảm mô phỏng đúng 14 kiểu.',
             'Cách thứ tư là TrivialAugment hình học, chỉ giữ phép hình học, và mới chạy 1 seed.'],
            ['Từ bảng bên phải có ba phát hiện.',
             'Thứ nhất, TrivialAugment tăng 0,045 trên tổng 0,070, tức đóng góp khoảng 64% mức tăng.',
             'Thứ hai, học đúng kiểu suy giảm thêm 0,025 trên kiểu đã thấy, nhưng trên kiểu chưa thấy thì hai cách chưa phân biệt được.'],
            ['Thứ ba, khi chỉ giữ phép hình học, kết quả còn thấp hơn baseline.',
             'Nghĩa là lợi ích của TrivialAugment chủ yếu đến từ các phép đổi sáng, màu và tương phản, vốn gần với các kiểu suy giảm.',
             'Vì vậy nhóm em không kết luận rằng mô hình được lợi nhờ augmentation nói chung.']]))

SLIDES.append(slide(3, 'Đánh giá cuối', 'Đánh giá cuối trên tập test',
           '',
           '''    <img class="fig" src="assets/hinh/sau_he.png" style="width:989px;max-width:100%;padding:8px" alt="Macro F1 của sáu phương pháp trên kiểu đã thấy và chưa thấy">
    <div class="cap">Hình 6. Macro F1 của sáu phương pháp trên tập test (vạch lỗi: độ lệch chuẩn 3 seed)</div>''',
           ['<b>Huấn luyện lại &gt; bộ chọn &gt; không xử lý</b> ở cả kiểu đã thấy và chưa thấy',
            'Huấn luyện lại với augmentation suy giảm còn giảm ECE: <b>0,069 → 0,014</b>'],
           [['Slide này gom kết quả của sáu phương pháp trên tập test.',
             'Cột xanh là 14 kiểu đã thấy, cột cam là 4 kiểu chưa thấy; ba phương pháp bên trái giữ nguyên mô hình, ba bên phải là huấn luyện lại.'],
            ['Ở cả hai nhóm kiểu, thứ tự đều giống nhau: huấn luyện lại cao nhất, rồi đến bộ chọn, thấp nhất là không xử lý.',
             'Trên kiểu đã thấy, augmentation suy giảm đạt 0,968, còn trên kiểu chưa thấy, khoảng cách hẹp lại và hai cách huấn luyện lại không còn phân biệt được.',
             'Lưu ý là mỗi hướng chỉ so với mốc của riêng nó: 0,869 cho xử lý ảnh và 0,898 cho huấn luyện lại.'],
            ['Oracle theo kiểu chỉ cao hơn bộ chọn rất ít, nên dư địa cải thiện bộ chọn không nhiều.',
             'Ngoài độ chính xác, huấn luyện lại với ảnh suy giảm còn giảm ECE từ 0,069 xuống 0,014, tức độ tin cậy sát với thực tế hơn.']]))

SLIDES.append(slide(3, 'Kiểm chứng 1', 'Kiểm chứng 1. Đổi nguồn ảnh',
           '',
           '''    <div class="two" style="grid-template-columns:1100px 1fr;gap:26px;align-items:center">
      <div class="col"><ul>
        <li><b>Bối cảnh</b>: TN1–TN7 chỉ làm suy giảm ảnh nhân tạo; thực tế ảnh còn khác vườn, máy, cách chụp</li>
        <li><b>Mục tiêu</b> (RQ4): mô hình và các phương pháp có còn hiệu quả với ảnh <b>nguồn khác</b>?</li>
        <li><b>Giả thiết</b> (ghi trước khi chạy)<ul><li><b>G1</b>: đổi nguồn ảnh làm macro F1 của mô hình giảm <b>ít nhất 0,10</b></li><li><b>G2</b>: xử lý ảnh (kỹ thuật cố định, bộ chọn) <b>không giúp</b>, vì ảnh Mendeley không mờ hay nhiễu theo kiểu của benchmark</li><li><b>G3</b>: TrivialAugment <b>hơn</b> mô hình baseline rõ rệt, vì phép đổi màu, tương phản, hình học gần với khác biệt giữa hai nguồn</li></ul></li>
        <li><b>Đầu vào</b>: các phương pháp đã khóa trên DurianLDD<ul><li>1.676 ảnh sạch Mendeley, 4 lớp chung</li></ul></li>
        <li><b>Đầu ra</b>: macro F1, so với ảnh sạch DurianLDD</li></ul></div>
      <div class="srcshift"><img class="fig" src="assets/hinh/doi_nguon.png" style="width:928px;max-width:100%;padding:4px;margin:0 auto" alt="Macro F1 trên DurianLDD và Mendeley">
      <div class="cap">Hình 0. Macro F1 trên ảnh sạch, 4 lớp chung</div>
''' + tiles([('m_tao', 'Đốm tảo'), ('m_chay', 'Cháy lá'), ('m_khoe', 'Lá khỏe'), ('m_phomopsis', 'Phomopsis')], 4, 'gap:8px;margin-top:8px') + '''
      <div class="cap">Ảnh mẫu 4 lớp của Mendeley</div></div>
    </div>''',
           ['<b>G1 đúng</b>: giảm <b class="r">0,21</b> (0,969 → 0,756), không do lỗi dữ liệu (huấn luyện trên Mendeley đạt 0,951)',
            '<b>G2 đúng</b>: bộ chọn còn giảm 0,007',
            '<b>G3 sai</b>: TrivialAugment chỉ +0,021, chưa đủ căn cứ',
            '<b class="r">Chưa phương pháp nào</b> khắc phục được việc đổi nguồn ảnh'],
           [['Đến đây mọi thực nghiệm đều dùng ảnh DurianLDD bị làm suy giảm nhân tạo.',
             'Ngoài thực tế, ảnh có thể vẫn rõ nét nhưng đến từ vườn khác, máy khác và cách chụp khác.',
             'Phép kiểm chứng thứ nhất trả lời vế sau của câu hỏi thứ tư: các phương pháp có còn hiệu quả với ảnh nguồn khác không.'],
            ['Trước khi chạy, nhóm em ghi sẵn ba giả thiết.',
             'Một, macro F1 sẽ giảm ít nhất 0,10.',
             'Hai, xử lý ảnh sẽ không giúp được, vì ảnh Mendeley không mờ hay nhiễu theo kiểu của benchmark.',
             'Ba, TrivialAugment sẽ hơn baseline rõ rệt, vì các phép đổi màu và tương phản gần với khác biệt giữa hai nguồn.'],
            ['Đầu vào là các phương pháp đã khóa trên DurianLDD, không huấn luyện lại, cùng 1.676 ảnh sạch Mendeley thuộc 4 lớp chung.',
             'Ở hình bên phải, mô hình giảm từ 0,969 xuống 0,756, tức khoảng 0,21, và các phương pháp khác cũng chỉ quanh mức đó.'],
            ['Giả thiết thứ nhất đúng, và không do lỗi dữ liệu, vì huấn luyện ngay trên Mendeley vẫn đạt 0,951.',
             'Giả thiết thứ hai cũng đúng, bộ chọn còn giảm thêm 0,007.',
             'Giả thiết thứ ba thì sai, TrivialAugment chỉ hơn 0,021 và chưa đủ căn cứ.',
             'Như vậy chưa phương pháp nào khắc phục được việc đổi nguồn ảnh.']], cls='tight'))

SLIDES.append(slide(3, 'Vì sao đổi nguồn ảnh', 'Vì sao đổi nguồn ảnh làm macro F1 giảm 0,21?',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 740px;gap:26px;align-items:center">
      <div class="col"><ul>
        <li><b>Không do lỗi dữ liệu</b>: huấn luyện ngay trên Mendeley đạt <b>0,951</b></li>
        <li><b>Không do cách nén ảnh</b>: nén Mendeley về đúng như DurianLDD (224, JPEG 75)<ul><li>Mô hình tham chiếu: 0,756 → 0,770 (+0,014, chưa phân biệt được)</li><li>Các mô hình huấn luyện lại còn giảm thêm 0,02–0,03</li></ul></li>
        <li><b>Lệch cả hai chiều</b>: huấn luyện trên Mendeley, thử trên DurianLDD<ul><li>0,989 → <b>0,555</b> (giảm 0,43, chiều xuôi giảm 0,22)</li><li>Cháy lá chỉ nhận đúng 17–59%</li></ul></li>
        <li><b>Không do nhãn mâu thuẫn</b>: huấn luyện gộp hai bộ<ul><li>DurianLDD <b>0,976</b>, Mendeley <b>0,985</b></li><li>Phomopsis → cháy lá: 27% → <b>0%</b></li></ul></li>
        <li><b>Cách chụp khác</b>: Mendeley cận một lá, DurianLDD cả cành, nền vườn</li></ul></div>
      <div><img class="fig" src="assets/hinh/doi_nguon_mau.png" style="width:100%;padding:6px" alt="Ảnh mẫu Mendeley và DurianLDD">
      <div class="cap">Hình 0. Ảnh mẫu theo lớp: Mendeley (4 cột trái) và DurianLDD (4 cột phải)</div></div>
    </div>''',
           ['Không do dữ liệu, cách nén hay nhãn: macro F1 giảm vì mô hình <b>chưa thấy nguồn ảnh mới</b>'],
           [['Mức giảm 0,21 lớn hơn hẳn mức 0,093 do ảnh suy giảm, nên nhóm em lần lượt loại trừ từng nguyên nhân.'],
            ['Đầu tiên, không phải lỗi dữ liệu, vì huấn luyện trên Mendeley vẫn đạt 0,951.',
             'Thứ hai, không phải cách nén ảnh.',
             'Nhóm em nén Mendeley về đúng 224 và JPEG 75 như DurianLDD, nhưng mô hình chỉ tăng 0,014, chưa phân biệt được, còn các mô hình huấn luyện lại còn giảm thêm.'],
            ['Thứ ba, nhóm em làm chiều ngược lại: huấn luyện trên Mendeley rồi thử trên DurianLDD.',
             'Mô hình đạt 0,989 trong miền nhưng chỉ còn 0,555, và lớp cháy lá chỉ nhận đúng 17 đến 59%.',
             'Tức là độ lệch xảy ra theo cả hai chiều, không phải do một bộ kém hơn.'],
            ['Thứ tư, không phải nhãn mâu thuẫn.',
             'Một mô hình học cả hai bộ đạt 0,976 trên DurianLDD và 0,985 trên Mendeley, và lỗi nhầm Phomopsis thành cháy lá giảm từ 27% xuống 0%.',
             'Nếu nhãn thực sự mâu thuẫn thì không thể tốt trên cả hai cùng lúc.'],
            ['Nguyên nhân còn lại là mô hình chưa từng thấy nguồn ảnh đó: như hình bên phải, Mendeley chụp cận một lá, còn DurianLDD chụp cả cành trên nền vườn.',
             'Khi có ảnh có nhãn từ nguồn mới để huấn luyện, khoảng giảm gần như biến mất.']]))

SLIDES.append(slide(3, 'Kiểm chứng 2', 'Kiểm chứng 2. Lặp lại toàn bộ quy trình trên Mendeley',
           '',
           '''    <div class="two" style="grid-template-columns:720px 1fr;gap:30px;align-items:center">
      <div class="col"><ul>
        <li><b>Mục tiêu</b>: kết luận RQ1–RQ3 có chỉ đúng riêng trên DurianLDD?</li>
        <li><b>Đầu vào</b>: Mendeley 6 lớp, 2.474 ảnh<ul><li>Train / val / test: 1.733 / 249 / 492</li></ul></li>
        <li><b>Làm lại từ đầu</b>, giữ nguyên cấu hình<ul><li>Swin-Tiny mới, 42 điều kiện</li><li>Kỹ thuật cố định, bộ chọn (giữ ngưỡng)</li><li>Huấn luyện lại, 1 seed</li></ul></li>
        <li><b>Đầu ra</b>: đối chiếu <b>5 kỳ vọng</b> ghi trước (<b>4/5</b> lặp lại)</li></ul></div>
      <div><img class="fig" src="assets/hinh/lap_lai.png" style="width:880px;max-width:100%;padding:6px" alt="Macro F1 của sáu phương pháp trên DurianLDD và Mendeley">
      <div class="cap">Hình 0. Macro F1 trung bình 42 điều kiện ảnh suy giảm (test)</div></div>
    </div>''',
           ['<b>K1</b> Thứ tự độ nhạy theo họ ảnh suy giảm giống DurianLDD: <b>lặp lại</b> ✓',
            '<b>K2</b> Không kỹ thuật cố định nào hơn trung bình (đúng), nhưng có <b>6 cặp có lợi mới</b>: làm nét cho ảnh mờ, lọc cho ảnh nhiễu ở <b>mức mạnh/nhẹ ngược với DurianLDD</b>, thêm lọc song phương cho <b>ảnh thiếu sáng</b>: <b>một phần</b>',
            '<b>K3</b> Bộ chọn tăng F1: <b>lặp lại</b> ✓',
            '<b>K4</b> Thứ tự huấn luyện lại: <b>lặp lại</b> ✓',
            '<b>K5</b> TrivialAugment hình học không có lợi: <b>lặp lại</b> ✓'],
           [['Phép kiểm chứng thứ hai trả lời một câu hỏi khác: kết luận của RQ1 đến RQ3 có chỉ đúng riêng trên DurianLDD không.'],
            ['Nhóm em làm lại toàn bộ quy trình trên Mendeley với đủ 6 lớp, 2.474 ảnh.',
             'Mọi cấu hình giữ nguyên: một Swin-Tiny mới, 42 điều kiện, kỹ thuật cố định, bộ chọn với nguyên ngưỡng cũ, và các cách huấn luyện lại với 1 seed.',
             'Trước khi chạy, nhóm em ghi sẵn 5 kỳ vọng để đối chiếu.'],
            ['Hình bên phải đặt hai bộ cạnh nhau, và thứ tự các phương pháp gần như giống hệt.',
             'Bộ chọn vẫn cao hơn không xử lý, augmentation suy giảm vẫn cao nhất, TrivialAugment hình học vẫn không hơn baseline.'],
            ['Đối chiếu bên dưới, bốn trên năm kỳ vọng được lặp lại.',
             'Kỳ vọng K2 chỉ đúng một phần.',
             'Vẫn không có kỹ thuật cố định nào hơn trung bình, nhưng các cặp có lợi khác đi: vẫn là làm nét cho ảnh mờ và lọc cho ảnh nhiễu, nhưng mức mạnh nhẹ phù hợp lại ngược với DurianLDD, và có thêm lọc song phương cho ảnh thiếu sáng.'],
            ['Như vậy các kết luận chính không chỉ đúng riêng trên một bộ dữ liệu.',
             'Tuy nhiên phép kiểm tra này mới chạy 1 seed, nên bằng chứng yếu hơn kết quả trên DurianLDD.']], cls='tight'))

SLIDES.append(slide(3, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           '',
           '''    <div class="two" style="grid-template-columns:660px 1fr;gap:50px;align-items:center">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:660px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc" style="height:600px"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nên mô hình dự đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ. Sau khi làm nét, vùng chú ý chuyển sang cành cây và dự đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều dự đoán sai.</div></div>
    </div>''',
           ['48 ca, 4 loại: bộ chọn sửa đúng thì chú ý quay về vùng ảnh sạch (IoU <b>0,44 → 0,61</b>)',
            'Huấn luyện lại giữ chú ý gần ảnh sạch hơn ở <b>7/8</b> nhóm ca'],
           [['Các con số cho biết mô hình đúng hay sai, nhưng chưa cho biết vì sao.',
             'Vì vậy nhóm em dùng Grad-CAM, trong đó vùng màu đỏ là vùng ảnh hưởng nhiều nhất đến dự đoán.'],
            ['Nhóm em chọn 48 ca ở mức 3, chia thành 4 loại: bộ chọn sửa đúng, bộ chọn làm sai, lớp rầy bị nhầm và huấn luyện lại sửa được.',
             'Hình bên trái là ba ví dụ, ứng với ba ô chữ bên phải.'],
            ['Ở hàng đầu, ảnh phân giải thấp được làm nét, và mô hình đoán đúng trở lại.',
             'Ở hàng thứ hai, ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ, sau khi làm nét thì vùng chú ý chuyển sang cành cây và dự đoán sai.',
             'Ở hàng thứ ba, tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều không cứu được.'],
            ['Để đo, nhóm em so vùng chú ý trên ảnh suy giảm với ảnh sạch bằng IoU.',
             'Khi bộ chọn sửa đúng, IoU tăng từ 0,44 lên 0,61, tức vùng chú ý quay về gần ảnh sạch.',
             'Mô hình huấn luyện lại giữ vùng chú ý gần ảnh sạch hơn ở 7 trên 8 nhóm ca.',
             'Vì các ca được chọn theo kết quả đúng sai, nhóm em chỉ đọc đây là xu hướng chung.']]))

SLIDES.append(slide(4, 'Kết luận', 'Kết luận: trả lời bốn câu hỏi nghiên cứu',
           '',
           '''    <div class="rqgrid"><div class="rqc"><div class="rqq"><b>RQ1</b> Khi chất lượng ảnh suy giảm, kết quả phân loại bị ảnh hưởng ở mức độ nào?</div><div class="rqa"><ul><li>Macro F1 giảm từ 0,962 xuống 0,869 (<b>−0,093</b>)</li><li>Nặng nhất ở mức 3: <b>JPEG</b> −0,375 và <b>mờ</b> −0,304</li><li>Lớp <b>rầy</b> chịu ảnh hưởng lớn nhất: recall còn <b>9%</b> khi mờ nặng</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ2</b> Để khắc phục, xử lý ảnh hay huấn luyện lại mô hình hiệu quả hơn?</div><div class="rqa"><ul><li><b>Huấn luyện lại</b> tăng <b>+0,070</b>, hiệu quả hơn khoảng <b>4 lần</b></li><li>Xử lý ảnh chỉ tăng <b>+0,017</b> (biết trước kiểu suy giảm: +0,020)</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ3</b> Chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cho mọi ảnh không?</div><div class="rqa"><ul><li><b>Có</b>: bộ chọn tăng <b>+0,017</b> (KTC 0,014–0,020)</li><li>Kỹ thuật cố định tốt nhất chỉ tăng <b>+0,001</b></li><li>Chỉ <b>5/33</b> cặp (kỹ thuật × kiểu suy giảm) có lợi</li><li>Mức tăng nhỏ: <b>1,7</b> điểm phần trăm</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ4</b> Kết quả có còn đúng với kiểu suy giảm mới hoặc ảnh từ nguồn khác không?</div><div class="rqa"><ul><li><b>Kiểu mới: còn đúng</b> (0,921–0,927 so với 0,897)</li><li><b>Bộ thứ hai: 4/5 kết luận lặp lại</b> (độ nhạy, bộ chọn, huấn luyện lại, TrivialAugment hình học); khác ở cặp kỹ thuật có lợi</li><li><b>Nguồn ảnh khác: không</b> (giảm 0,21); cần thêm ảnh có nhãn của nguồn mới</li></ul></div></div></div>''',
           ['Ảnh suy giảm làm giảm macro F1, <b>huấn luyện lại</b> khắc phục tốt nhất; <b>đổi nguồn ảnh</b> cần thêm ảnh có nhãn từ nguồn mới'],
           [['Quay lại bốn câu hỏi nghiên cứu, nhóm em xin trả lời lần lượt.'],
            ['Với RQ1, ảnh suy giảm làm macro F1 giảm từ 0,962 xuống 0,869.',
             'Nén JPEG và mờ gây hại nặng nhất, còn lớp rầy chịu ảnh hưởng nhiều nhất vì dấu hiệu bệnh rất nhỏ.'],
            ['Với RQ2, huấn luyện lại tăng 0,070, gấp khoảng bốn lần mức 0,017 của xử lý ảnh.',
             'Ngay cả khi biết trước kiểu suy giảm, xử lý ảnh cũng chỉ tăng 0,020.'],
            ['Với RQ3, câu trả lời là có.',
             'Bộ chọn tăng 0,017 và có ý nghĩa thống kê, trong khi kỹ thuật cố định tốt nhất chỉ tăng 0,001, vì mỗi kỹ thuật chỉ có lợi với số ít kiểu suy giảm.',
             'Dù vậy, mức tăng này vẫn nhỏ.'],
            ['RQ4 có câu trả lời hai mặt.',
             'Với kiểu suy giảm mới, kết luận vẫn đúng, và trên bộ thứ hai, 4 trên 5 kết luận được lặp lại.',
             'Nhưng khi đổi nguồn ảnh, macro F1 giảm 0,21 và chưa phương pháp nào khắc phục được, trừ khi có thêm ảnh có nhãn của nguồn mới.']]))

SLIDES.append(slide(4, 'Giá trị và hạn chế', 'Đóng góp, hạn chế và hướng phát triển',
           '',
           '''    <div class="box g" style="margin-bottom:16px;display:flex;gap:28px;align-items:center"><div style="flex:1"><h3 style="font-size:42px">Kết quả cho thấy</h3><ul>
      <li><b>Xử lý ảnh</b> chỉ tăng <b class="r">+0,017</b>, lợi ích chủ yếu từ <b>làm nét ảnh mờ</b></li>
      <li><b>Huấn luyện lại</b> tăng <b class="r">+0,070</b>, kiểu chưa thấy vẫn +0,024–0,030</li>
      <li><b>Đổi nguồn ảnh</b> giảm <b class="r">0,21</b>, nặng hơn ảnh suy giảm (0,093)</li>
      <li><b>Bộ dữ liệu thứ hai</b>: <b class="r">4/5</b> kết luận lặp lại</li></ul></div>
      <svg class="mini" viewBox="0 0 700 290" width="640" height="265" role="img" aria-label="Thay đổi macro F1"><text x="350" y="26" text-anchor="middle" font-size="24" font-weight="700" fill="#1f3a30">Thay đổi macro F1</text><line x1="500" y1="44" x2="500" y2="284" stroke="#33584c" stroke-width="2"/><g font-size="23" fill="#1f3a30"><text x="190" y="86" text-anchor="end">Ảnh suy giảm</text><rect x="422" y="62" width="78" height="38" rx="3" fill="#e45756"/><text x="414" y="90" text-anchor="end" font-weight="700">−0,093</text><text x="190" y="146" text-anchor="end">Đổi nguồn ảnh</text><rect x="290" y="122" width="210" height="38" rx="3" fill="#b83a3a"/><text x="282" y="150" text-anchor="end" font-weight="700">−0,210</text><text x="190" y="206" text-anchor="end">Xử lý ảnh</text><rect x="500" y="182" width="17" height="38" rx="3" fill="#8aa0b8"/><text x="528" y="210" font-weight="700">+0,017</text><text x="190" y="266" text-anchor="end">Huấn luyện lại</text><rect x="500" y="242" width="70" height="38" rx="3" fill="#4a9a6b"/><text x="582" y="270" font-weight="700">+0,070</text></g></svg></div>
    <div class="two" style="align-items:stretch"><div class="box"><h3 style="font-size:42px">Hạn chế</h3><ul><li><b>Ngưỡng bộ chọn không dùng lại được</b> cho nguồn mới: xử lý 13,1% ảnh Mendeley so với 1,4%</li><li><b>Đổi nguồn ảnh chưa khắc phục được</b> nếu không có ảnh có nhãn của nguồn mới</li><li>Ảnh suy giảm chỉ là <b>mô phỏng</b>, chưa phải ảnh thật</li><li><b>1 seed</b> cho TrivialAugment hình học và lần lặp lại trên Mendeley; chỉ thử <b>Swin-Tiny</b></li></ul></div><div class="box"><h3 style="font-size:42px">Hướng phát triển</h3><ul><li><b>Hiệu chỉnh lại ngưỡng bộ chọn</b> theo nguồn mới</li><li><b>Gán nhãn ít ảnh vườn mới</b> rồi huấn luyện gộp (đã đạt 0,985), đo cần bao nhiêu ảnh là đủ</li><li><b>Kết hợp TrivialAugment với augmentation suy giảm</b>: mỗi cách mạnh ở một loại kiểu suy giảm</li><li><b>Thu ảnh thực địa kém chất lượng có nhãn</b>, chạy thêm seed và kiến trúc khác</li></ul></div></div>''',
           [],
           [['Từ các câu trả lời trên, nhóm em tóm lại kết quả, hạn chế và hướng phát triển.'],
            ['Ô phía trên là những gì kết quả cho thấy.',
             'Xử lý ảnh chỉ tăng 0,017, lợi ích chủ yếu từ làm nét ảnh mờ.',
             'Huấn luyện lại tăng 0,070, và trên kiểu chưa thấy vẫn tăng khoảng 0,024 đến 0,030.',
             'Đổi nguồn ảnh làm giảm 0,21, nặng hơn cả ảnh suy giảm, nghĩa là khi đem ra thực tế, khác biệt về nguồn ảnh là rủi ro lớn hơn.'],
            ['Về hạn chế, lớn nhất là ngưỡng của bộ chọn không dùng lại được cho nguồn mới: trên Mendeley nó xử lý 13,1% ảnh, so với 1,4% trên DurianLDD.',
             'Việc đổi nguồn ảnh cũng chưa khắc phục được nếu không có ảnh có nhãn của nguồn mới.',
             'Ngoài ra ảnh suy giảm chỉ là mô phỏng, một số phép đo mới chạy 1 seed, và mới thử trên Swin-Tiny.'],
            ['Từ đó, hướng tiếp theo là hiệu chỉnh lại ngưỡng bộ chọn theo nguồn mới.',
             'Thứ hai là gán nhãn một ít ảnh vườn mới rồi huấn luyện gộp, và đo xem cần bao nhiêu ảnh là đủ.',
             'Thứ ba là kết hợp TrivialAugment với augmentation suy giảm, vì một cách mạnh trên kiểu chưa thấy, cách kia mạnh trên kiểu đã thấy.',
             'Cuối cùng là thu thập ảnh thực địa kém chất lượng có nhãn để kiểm tra trên ảnh thật.']]))

# (tác giả, tên bài, link, nơi đăng)
REFERENCES = [
    ('T. B. Nguyen-Tat, D. T. Nong', 'Lightweight deep learning framework and real-world dataset for durian leaf disease detection in smart agriculture', DLDD, '<i>Displays</i>, 93, 103451, 2026'),
    ('T. N. Thanh et al', 'A durian leaf image dataset of common diseases in Vietnam for agricultural diagnosis', MEND, '<i>Data in Brief</i>, 61, 111845, 2025'),
    ('Z. Liu et al', 'Swin Transformer: Hierarchical vision transformer using shifted windows', SWIN, '<i>ICCV</i>, 9992–10002, 2021'),
    ('S. G. Müller, F. Hutter', 'TrivialAugment: Tuning-free yet state-of-the-art data augmentation', TA, '<i>ICCV</i>, 2021'),
    ('D. Hendrycks, T. Dietterich', 'Benchmarking neural network robustness to common corruptions and perturbations', INC, '<i>ICLR</i>, 2019'),
    ('Y. Pei et al', 'Effects of image degradations to CNN-based image classification', PEI, 'arXiv:1810.05552, 2018'),
    ('K. Xiang, D. Shi, X. Zhu', 'Quantifying the reliability gap in cross-domain plant disease classification', XIANG, '<i>Frontiers in Plant Science</i>, 17, 1826962, 2026'),
]

SLIDES.append(slide(5, 'Tài liệu tham khảo', 'Tài liệu tham khảo', '',
           '    <div id="refs">' + ''.join(f'<p>{authors}. {link(name, url)}. {venue}.</p>' for authors, name, url, venue in REFERENCES) + '</div>', '',
           [['Đây là các tài liệu chính được nhắc đến trong bài.',
             'Danh sách đầy đủ nằm trong báo cáo.']]))

SLIDES.append(cover('Cảm ơn', 'Kết thúc', '''  <div class="thanks">
    <div>Cảm ơn thầy và các bạn đã lắng nghe</div>
    <p>Nhóm 6: Vũ Thị Ngọc Mai, Lê Hoàng Thái<br>Mã nguồn: github.com/meo225/durian-leaf-disease-robustness</p>
  </div>''',
           [['Phần trình bày của nhóm em đến đây là hết.',
             'Em cảm ơn thầy và các bạn đã lắng nghe, nhóm em rất mong nhận được câu hỏi và góp ý.'],
            ['<b>Câu hỏi có thể gặp</b>'],
            ['<b>Vì sao xử lý ảnh có mức tăng thấp?</b>',
             'Vì kỹ thuật có lợi cho kiểu suy giảm này lại gây hại cho kiểu khác, và ngay cả khi biết trước kiểu suy giảm, mức tăng cũng chỉ khoảng 0,02.'],
            ['<b>Vì sao không so trực tiếp 0,968 với 0,869?</b>',
             'Vì hai mô hình khác cấu hình huấn luyện, mốc đúng của huấn luyện lại là 0,898.'],
            ['<b>Con số 0,096 trong báo cáo trước đây là gì?</b>',
             'Đó là so giữa hai mô hình khác cấu hình và chỉ chạy một lần, so trong cùng cấu hình với 3 seed thì mức tăng là 0,070.'],
            ['<b>Nếu đưa ảnh thực tế hoàn toàn mới vào thì sao?</b>',
             'Macro F1 có thể giảm khoảng 0,21, nên cách hiệu quả nhất là gán nhãn thêm ảnh của vườn mới và huấn luyện cùng dữ liệu cũ.'],
            ['<b>Tập test có được dùng nhiều lần không?</b>',
             'Có, khi đo độ nhạy và khảo sát kỹ thuật xử lý, các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md.',
             'Mô hình và ngưỡng đều chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.'],
            ['<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b>',
             'Có một phần: danh sách kỹ thuật dựa trên khảo sát ở test, còn ngưỡng chỉ chọn trên validation, và trên Mendeley bộ chọn vẫn tăng khoảng 0,02.'],
            ['<b>Swin-Tiny có được chọn từ đầu không?</b>',
             'Không, ban đầu là ConvNeXt-Tiny, Swin-Tiny được thêm sau và chỉ chọn dựa trên validation với 3 lần chạy.'],
            ['<b>Vì sao dùng ảnh tuyết?</b>',
             'Các kiểu chưa thấy được chọn theo quy tắc cố định trước khi xem kết quả, nên có cả kiểu không thật sự hợp với vườn sầu riêng như tuyết.']]))


# Người trình bày, theo phân công ở buổi giữa kỳ: Thái nói trang 6 đến 12 (cấu hình, benchmark, ba hướng, TN1 đến TN4),
# Mai nói các trang còn lại. Slide có nội dung mới so với giữa kỳ thì để trống.
THAI = {'Benchmark 14 × 3', 'Độ đo đánh giá', 'Cấu hình huấn luyện', 'TN1 Baseline Model', 'TN2 Độ nhạy',
        'TN3 Một kỹ thuật cố định', 'TN4 Huấn luyện lại', 'Phân tích lỗi',
        'Kết luận', 'Giá trị và hạn chế', 'Tài liệu tham khảo', 'Cảm ơn'}
MAI = {'Đánh giá cuối', 'Kiểm chứng 1', 'Kiểm chứng 2', 'Vì sao đổi nguồn ảnh', 'Hai hướng tiếp cận', 'TN6 Kiểu suy giảm chưa thấy', 'Trang bìa', 'Giới thiệu bài toán', 'Nghiên cứu liên quan', 'Câu hỏi nghiên cứu', 'Phương pháp thực hiện', 'Bộ dữ liệu',
       'TN5 Bộ chọn', 'TN7 TrivialAugment'}


def nguoi_noi(match):
    toc = match.group(1)
    who = 'Thái' if toc in THAI else 'Mai' if toc in MAI else ''
    # Không hiện trên slide, chỉ ghi vào thuộc tính để ô lời thuyết trình biết ai nói
    return match.group(0)[:-1] + (f' data-who="{who}"' if who else '') + '>'


def build():
    slides = ''.join(f'<!-- {number} -->\n{content}' for number, content in enumerate(SLIDES, 1))
    slides = re.sub(r'<section class="slide[^"]*"[^>]*data-title="([^"]*)"[^>]*>', nguoi_noi, slides)
    # Đánh số hình theo thứ tự xuất hiện, để chèn hay bỏ slide không phải sửa tay
    counter = iter(range(1, 100))
    slides = re.sub(r'<div class="cap">Hình \d+\.', lambda m: f'<div class="cap">Hình {next(counter)}.', slides)
    return (HERE / 'khung.html').read_text(encoding='utf-8').replace('{{SLIDES}}', slides)


if __name__ == '__main__':
    (HERE / 'index.html').write_text(build(), encoding='utf-8', newline='\n')
    print(f'{len(SLIDES)} slide')
