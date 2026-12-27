"""Tạo slides/index.html từ nội dung trong file này, khung trang ở khung.html và sơ đồ ở so_do.py.

    python slides/tao_slide.py

Sửa nội dung slide ở đây, đừng sửa thẳng index.html. Kiểu dáng nằm ở style.css.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from so_do import bo_chon, hai_huong, quy_trinh

XIANG = 'https://doi.org/10.3389/fpls.2026.1826962'
PEI = 'https://arxiv.org/abs/1810.05552'
DLDD = 'https://doi.org/10.1016/j.displa.2026.103451'
MEND = 'https://doi.org/10.1016/j.dib.2025.111845'
INC = 'https://arxiv.org/abs/1903.12261'
SWIN = 'https://arxiv.org/abs/2103.14030'
TA = 'https://arxiv.org/abs/2103.10158'


def link(label, url):
    return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'


def asides(notes, kind, old, diff):
    """Hai phần ẩn đi kèm mỗi slide: lời thuyết trình, và điểm khác so với slide giữa kỳ (`old` là số trang giữa kỳ, cách nhau bằng dấu phẩy)."""
    return (f'  <aside class="notes">{"".join(f"<p>{x}</p>" for x in notes)}</aside>\n'
            f'  <aside class="diff" data-kind="{kind}" data-old="{old}"><ul>{"".join(f"<li>{x}</li>" for x in diff)}</ul></aside>\n')


def slide(section, toc, title, lead, body, end, notes, kind, old, diff, rq=''):
    """Một slide nội dung: tiêu đề, câu dẫn, phần chính, câu chốt. `section` là số thứ tự mục trên thanh điều hướng, `toc` là tên ngắn ở mục lục."""
    badge = f'<span class="rq">{rq}</span>' if rq else ''
    end = f'    <div class="end">{end}</div>\n' if end else ''
    return f'''<section class="slide" data-sec="{section}" data-title="{toc}">
  <div class="body k">
    <div class="h">{badge}{title}</div>
    <div class="lead">{lead}</div>
{body}
{end}  </div>
{asides(notes, kind, old, diff)}</section>

'''


COVER_PHOTOS = ('sach brightness_dark color_cast blur contrast_high contrast_low glare shadow noise lowlight lowres brightness_bright sach '
                'motion_blur brightness_dark jpeg lowlight contrast_high contrast_low glare color_cast sensor_noise blur shadow sach').split()


def cover(toc, group, body, notes, kind, old, diff):
    """Trang bìa và trang cảm ơn: nền là một lá sầu riêng ở nhiều tình trạng ảnh."""
    photos = ''.join(f'<img src="assets/img/s_{name}.jpg" alt="">' for name in COVER_PHOTOS)
    return f'''<section class="slide cover" data-title="{toc}" data-group="{group}">
  <div class="photos">{photos}</div>
  <div class="shade"></div>
{body}
{asides(notes, kind, old, diff)}</section>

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
           ['Em chào thầy và các bạn. Nhóm em là nhóm 6, gồm Ngọc Mai và Hoàng Thái.',
            'Đồ án của nhóm em đánh giá độ bền của mô hình phân loại bệnh lá sầu riêng khi chất lượng ảnh đầu vào suy giảm, đồng thời so sánh hai hướng khắc phục là xử lý ảnh trước khi phân loại và huấn luyện lại mô hình.'],
           'sua', '1', ['Thêm nhãn "Báo cáo cuối kỳ".', 'Đổi ảnh nền thành một lá sầu riêng qua 14 kiểu ảnh hỏng, đúng chủ đề đồ án.']))

SLIDES.append(slide(0, 'Đặt vấn đề', 'Đặt vấn đề: chất lượng ảnh trong điều kiện thực địa',
           'Người trồng có thể chụp lá bằng điện thoại để mô hình nhận diện bệnh. Nhưng ảnh chụp vội ngoài vườn rất dễ bị mờ, thiếu sáng hoặc nhiễu.',
           tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 4, 'gap:30px;width:1500px;margin:0 auto'),
           f'Khi ảnh thực tế khác ảnh lúc học, kết quả có thể giảm mạnh. Trong {link("một nghiên cứu năm 2026", XIANG)}, ResNet-50 giảm từ 99,73% còn <b class="r">32,05%</b> khi chuyển từ ảnh phòng thí nghiệm sang ảnh thực địa.',
           ['Bốn ảnh trên slide là cùng một chiếc lá. Ảnh đầu là ảnh gốc, ba ảnh còn lại được mô phỏng mờ, thiếu sáng và nhiễu. Đây là những lỗi có thể gặp khi chụp bằng điện thoại ngoài vườn, và chúng làm dấu hiệu bệnh khó quan sát hơn.',
            'Các mô hình phân loại bệnh lá thường được đánh giá trên ảnh cùng nguồn với ảnh huấn luyện, nên điểm số chưa phản ánh đầy đủ điều kiện sử dụng thực tế. Theo Xiang và cộng sự năm 2026, độ chính xác của ResNet-50 giảm từ 99,73% xuống 32,05% khi chuyển từ ảnh phòng thí nghiệm sang ảnh thực địa.',
            'Kết quả đó phản ánh việc thay đổi nguồn ảnh nói chung, không riêng chất lượng ảnh. Vì vậy, nhóm em tách hai yếu tố này ra để đo riêng trên lá sầu riêng.'],
           'sua', '2', ['Viết thành câu có mở và có kết.', 'Nguồn gắn link ngay tại chỗ.']))

qs = [('RQ1', 'Ảnh kém chất lượng làm giảm kết quả <b>bao nhiêu</b>?'), ('RQ2', 'Nên <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình?'),
      ('RQ3', 'Chọn cách xử lý <b>theo từng ảnh</b> có tốt hơn không?'), ('RQ4', 'Kết quả còn đúng khi gặp <b>kiểu ảnh hỏng mới</b> hoặc <b>nguồn ảnh khác</b> không?')]
SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           'Từ vấn đề đó, nhóm đi lần lượt từ đo thiệt hại, tìm cách khắc phục, đến kiểm tra xem kết quả có đáng tin không.',
           '    <div class="qs">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in qs) + '</div>',
           f'Trên ảnh tự nhiên, {link("Pei và cộng sự (2018)", PEI)} thấy huấn luyện lại tốt hơn khôi phục ảnh. Với lá sầu riêng, nhóm chưa tìm thấy so sánh tương tự.',
           ['Đồ án trả lời bốn câu hỏi. Câu thứ nhất đo mức ảnh hưởng của chất lượng ảnh đến kết quả phân loại.',
            'Câu thứ hai so sánh hai hướng khắc phục là xử lý ảnh và huấn luyện lại. Câu thứ ba xét riêng hướng xử lý ảnh, xem việc chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cố định hay không.',
            'Câu thứ tư được bổ sung sau giữa kỳ, nhằm kiểm tra các kết quả trên với kiểu ảnh hỏng chưa học và với một nguồn ảnh khác.',
            'Về nghiên cứu liên quan, Pei và cộng sự đã so sánh hai hướng này trên ảnh tự nhiên. Trong phạm vi tài liệu đã khảo sát, nhóm em chưa tìm thấy so sánh tương tự cho lá sầu riêng.'],
           'sua', '3', ['Thêm RQ4.', 'Thêm câu dẫn cho thấy bốn câu hỏi nối nhau thế nào.']))

SLIDES.append(slide(0, 'Quy trình nghiên cứu', 'Quy trình nghiên cứu tổng quát',
           'Bốn câu hỏi được trả lời lần lượt trên cùng một quy trình, từ lúc có ảnh đến lúc kiểm tra lại kết quả.',
           quy_trinh(),
           'Kết quả được chấm bằng <b>macro F1</b>, tức F1 trung bình của 5 lớp. Càng gần 1 càng tốt.',
           ['Đây là quy trình chung của đồ án, đọc từ trái sang phải. Các nhãn RQ cho biết mỗi câu hỏi được trả lời ở bước nào.',
            'Từ bộ DurianLDD, nhóm em gom các ảnh gần trùng rồi chia thành tập train, validation và test. Tiếp theo, nhóm em tạo 42 điều kiện ảnh hỏng để đo mức ảnh hưởng, rồi áp dụng hai hướng khắc phục. Các phương pháp được đánh giá trên cùng 888 ảnh test.',
            'Thước đo chính là macro F1, tức trung bình F1 của năm lớp, nên mỗi lớp có trọng số như nhau. Bước cuối kiểm chứng kết quả với kiểu ảnh hỏng mới và nguồn ảnh khác.'],
           'moi', '4,8', ['<b>Mới:</b> sơ đồ toàn bộ quy trình, gắn RQ vào từng bước.']))

SLIDES.append(slide(1, 'Dữ liệu', 'Dữ liệu thực nghiệm',
           'Nhóm dùng hai bộ ảnh lá sầu riêng tại Việt Nam: một bộ để huấn luyện và đánh giá, một bộ từ nguồn khác để kiểm chứng kết quả.',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1330px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ dữ liệu chính: {link("DurianLDD", DLDD)}</h3>4.437 ảnh, 5 lớp như hình trên.<br>Train 3.105, validation 444, test 888.</div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3>2.474 ảnh, 6 lớp.<br>Đã loại 121 ảnh gần trùng với bộ chính.</div>
    </div>''',
           'Các ảnh gần giống nhau luôn nằm chung một tập, để mô hình không bị chấm trên ảnh gần như đã học.',
           ['Bộ dữ liệu chính là DurianLDD, gồm 4.437 ảnh thuộc năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
            'Khi kiểm tra dữ liệu, nhóm em phát hiện cách chia gốc có 3 cặp ảnh gần trùng nằm ở hai tập khác nhau. Số lượng này nhỏ, nhưng để tránh rò rỉ dữ liệu, nhóm em gom ảnh gần trùng thành cụm và chia lại theo cụm. Bộ dữ liệu không có mã cây, nên nhóm em chưa loại trừ được trường hợp ảnh của cùng một cây nằm ở hai tập.',
            'Bộ thứ hai là Mendeley, chụp tại Bình Phước và Tiền Giang, đã được tách nền. Sau khi loại 121 ảnh gần trùng với bộ chính, còn lại 2.474 ảnh. Bộ này chỉ dùng cho câu hỏi thứ tư.'],
           'sua', '5,27,28', ['Gộp 3 slide dữ liệu thành một.', '<b>Mới:</b> bộ Mendeley.', 'Tên bộ dữ liệu là link đến bài gốc.']))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(1, '42 điều kiện ảnh hỏng', 'Tạo ảnh hỏng có kiểm soát: 14 kiểu × 3 mức',
           'Để đo được từng kiểu ảnh hỏng gây hại bao nhiêu, nhóm lấy chính ảnh gốc rồi làm hỏng theo 42 điều kiện.',
           tiles(fam, 8, 'font-size:27px;width:1640px;margin:0 auto'),
           f'Chiếc lá và nhãn bệnh không đổi, nên điểm giảm là do chất lượng ảnh. Nhóm còn để dành 4 kiểu từ bộ chuẩn {link("ImageNet-C", INC)} mà mô hình chưa từng học.',
           ['Để đo riêng ảnh hưởng của chất lượng ảnh, nhóm em tạo ảnh hỏng từ chính ảnh gốc. Có 14 kiểu, mỗi kiểu ba mức nhẹ, vừa và nặng, tổng cộng 42 điều kiện.',
            'Do nội dung lá và nhãn bệnh được giữ nguyên, chênh lệch điểm giữa ảnh gốc và ảnh hỏng có thể quy cho phép biến đổi. Các mức được chọn trên tập validation và cố định trước khi đánh giá trên tập test.',
            'Hạn chế của cách làm này là ảnh hỏng được mô phỏng, nên chưa chắc phản ánh đúng ảnh hỏng ngoài thực địa.',
            'Ngoài 14 kiểu trên, nhóm em giữ riêng 4 kiểu từ ImageNet-C, không dùng khi huấn luyện, để trả lời câu hỏi thứ tư.'],
           'sua', '7,31', ['Thay bảng tên tiếng Anh bằng ảnh thật.', 'Giải thích vì sao phải tự làm hỏng ảnh.']))

SLIDES.append(slide(2, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           'Khi ảnh hỏng làm mô hình đoán sai, có thể can thiệp ở một trong hai chỗ, đánh dấu bằng nền xanh lá.',
           hai_huong(),
           f'Hướng 2 có hai cách: {link("<b>TrivialAugment</b>", TA)} (biến đổi ngẫu nhiên) và <b>tăng cường suy giảm</b> (học trước ảnh hỏng).',
           ['Nhóm em so sánh hai hướng khắc phục, khác nhau ở vị trí can thiệp.',
            'Ở hướng thứ nhất, ảnh hỏng được bộ chọn xử lý trước khi phân loại. Mô hình được giữ nguyên, trọng số không thay đổi.',
            'Ở hướng thứ hai, phép biến đổi được áp dụng lên ảnh huấn luyện và mô hình được huấn luyện lại, nên trọng số thay đổi, thể hiện bằng mũi tên vòng trên sơ đồ. Khi dự đoán, ảnh hỏng được đưa thẳng vào mô hình.',
            'Hướng thứ hai có hai phương án. TrivialAugment chọn ngẫu nhiên một phép biến đổi tổng quát cho mỗi ảnh. Tăng cường suy giảm dùng chính 14 kiểu ảnh hỏng vừa trình bày.'],
           'sua', '4,8,12,16', ['Thay hai khung chữ bằng sơ đồ, thấy ngay mỗi hướng can thiệp ở khâu nào.']))

SLIDES.append(slide(2, 'Bộ chọn', 'Bộ chọn xử lý ảnh thích ứng',
           'Không kỹ thuật nào hợp với mọi ảnh, nên bộ chọn đo ảnh trước, rồi mới chọn một trong ba cách.',
           bo_chon(),
           '<b class="r">Chọn nhầm còn hại hơn để yên.</b> Làm nét ảnh nhiễu chỉ khiến hạt nhiễu nổi rõ hơn, nên phải xét nhiễu trước.',
           ['Bộ chọn là một tập luật, không phải mô hình học sâu. Với mỗi ảnh, bộ chọn đo mức nhiễu, độ sáng và độ mờ, rồi xét lần lượt ba trường hợp.',
            'Nếu ảnh có nhiễu cao và đủ sáng, bộ chọn khử nhiễu bằng lọc song phương. Nếu ảnh mờ và ít nhiễu, bộ chọn làm nét bằng unsharp mask. Các trường hợp còn lại được giữ nguyên.',
            'Điều kiện nhiễu được xét trước vì làm nét sẽ khuếch đại nhiễu. Trong thí nghiệm, làm nét mạnh khiến macro F1 trên ảnh nhiễu giảm 0,38.',
            '<i>Nếu thầy hỏi ngưỡng:</i> khử nhiễu khi mức nhiễu từ 0,0106 và độ sáng từ 0,3078. Làm nét khi phương sai MSCN không quá 0,180 và mức nhiễu không quá 0,0034. Bốn ngưỡng đều được chọn trên validation.'],
           'sua', '13,33,35', ['Vẽ thành sơ đồ quyết định, có ảnh trước và sau.', 'Ngưỡng nằm ở lời thuyết trình.']))

SLIDES.append(slide(3, 'Mô hình tham chiếu', 'Lựa chọn mô hình tham chiếu',
           'Trên ảnh sạch, ba mạng dưới đây gần như ngang điểm. Vì vậy nhóm chọn theo mức giảm khi ảnh bị suy giảm chất lượng.',
           '''    <table class="kt"><tr><th>Mô hình</th><th style="width:330px">F1 trên ảnh sạch</th><th style="width:900px">F1 mất đi khi ảnh hỏng (càng ngắn càng tốt)</th></tr>
''' + ''.join(f'      <tr{h}><td>{a}</td><td>{f}</td><td><div class="bars" style="display:block"><div class="v"><i class="{c}" style="width:{w * 2300:.0f}px"></i><b>{t}</b></div></div></td></tr>\n'
              for a, f, w, t, c, h in ((link('Swin-Tiny', SWIN), '0,962', .136, '0,136', '', ' class="hl"'), ('ConvNeXt-Tiny', '0,964', .219, '0,219', 'gray', ''), ('ResNet-50', '0,964', .260, '0,260', 'gray', ''))) + '''    </table>
    <div class="note">Ảnh sạch: tập test. Mức mất đi: tập validation, 5 kiểu ảnh hỏng, trung bình 3 lần chạy.</div>''',
           'Swin-Tiny mất ít điểm nhất nên được chọn. Nhóm cũng thử MobileNetV3-Small (0,937) và HOG + SVM (0,407), nhưng cả hai kém hơn ngay từ ảnh sạch.',
           ['Trước khi so sánh hai hướng, nhóm em chọn một mô hình tham chiếu.',
            'Trên ảnh sạch của tập test, ba mạng đạt từ 0,962 đến 0,964. Khoảng tin cậy của chúng chồng lên nhau, nên không xếp hạng được bằng tiêu chí này.',
            'Do đó, nhóm em xét thêm mức giảm trên 5 kiểu ảnh hỏng, đo trên validation và lấy trung bình 3 lần chạy. Swin-Tiny giảm 0,136, thấp hơn ConvNeXt-Tiny với 0,219 và ResNet-50 với 0,260, nên được chọn.',
            'MobileNetV3-Small và HOG kết hợp SVM có điểm trên ảnh sạch thấp hơn nên không được chọn. Các kết quả tiếp theo đều dùng kiến trúc Swin-Tiny.'],
           'sua', '9,29,30', ['Chỉ giữ 3 dòng cần để ra quyết định.', 'Giải thích cách đọc cột mức mất đi.']))

SLIDES.append(slide(3, 'RQ1: ảnh hưởng của chất lượng ảnh', 'Ảnh hưởng của chất lượng ảnh đến kết quả phân loại',
           'Trung bình trên 42 điều kiện, macro F1 giảm từ 0,962 còn <b class="r">0,869</b>; 34 điều kiện giảm có ý nghĩa thống kê. Mức giảm khác nhau rõ rệt giữa các kiểu ảnh hỏng.',
           '''    <div class="two" style="grid-template-columns:1160px 1fr;gap:60px;align-items:center">
      <div class="col"><div class="sub">F1 mất đi ở mức nặng: 5 kiểu hại nhất và kiểu nhẹ nhất</div>''' + bars(
               [('Nén JPEG', .375, '0,375', 'neg'), ('Mờ', .304, '0,304', 'neg'), ('Quá sáng', .259, '0,259', 'neg'), ('Mờ chuyển động', .204, '0,204', 'neg'), ('Nhiễu', .196, '0,196', 'neg'), ('Tương phản thấp', .011, '0,011', 'gray')], 1750, 300, 'gon') + '''</div>
      <div><div class="big xxl r" style="margin-bottom:0">9%</div>là số lá bị rầy mà mô hình còn nhận ra khi ảnh mờ nặng</div>
    </div>''',
           'Bệnh có dấu hiệu nhỏ như vết rầy chích là dễ bị bỏ sót nhất, có thể vì vết chích biến mất khi ảnh mờ.',
           ['Với câu hỏi thứ nhất, macro F1 trung bình trên 42 điều kiện là 0,869, giảm 0,093 so với 0,962 trên ảnh sạch. Có 34 trên 42 điều kiện giảm có ý nghĩa thống kê, theo kiểm định McNemar với hiệu chỉnh Holm.',
            'Mức giảm khác nhau giữa các kiểu. Ở mức nặng, nén JPEG giảm nhiều nhất với 0,375, tiếp theo là mờ với 0,304. Tương phản thấp chỉ giảm 0,011 và không có ý nghĩa thống kê. Thứ tự này phụ thuộc vào các mức mà nhóm em đã chọn cho từng kiểu.',
            'Xét theo lớp, lá bị rầy chịu ảnh hưởng lớn nhất khi ảnh mờ. Ở mức mờ nặng, tỉ lệ nhận ra lớp này giảm từ khoảng 97% còn 9%. Một cách giải thích hợp lý là vết chích nhỏ bị mất chi tiết khi ảnh mờ, nhưng nhóm em chưa kiểm chứng trực tiếp nguyên nhân này.'],
           'sua', '10,22', ['Thay heatmap 14 dòng bằng 6 cột và một con số.', 'Đổi "recall 0,09" thành cách nói dễ hiểu.'], 'RQ1'))

SLIDES.append(slide(3, 'RQ3: hiệu quả của bộ chọn', 'Hiệu quả của bộ chọn xử lý theo từng ảnh',
           'So với để nguyên ảnh, nhóm đo mức tăng macro F1 của ba cách xử lý, từ đơn giản nhất đến lý tưởng nhất.',
           '''    <div class="three">
      <div class="box"><div class="big dim">+0,001</div><b>Một kỹ thuật cho mọi ảnh</b><br>Tốt nhất là gamma, mà gần như không tăng.</div>
      <div class="box g"><div class="big">+0,017</div><b>Bộ chọn</b><br>Xem từng ảnh rồi quyết định. Từ 0,869 lên 0,886.</div>
      <div class="box"><div class="big dim">+0,020</div><b>Trường hợp lý tưởng</b><br>Giả sử biết trước ảnh hỏng kiểu gì.</div>
    </div>''',
           'Mức tăng nhỏ nhưng đã đạt khoảng 86% mức lý tưởng, rõ nhất ở ảnh mờ và nhiễu. Đôi khi bộ chọn nhầm ảnh bóng đổ hoặc tương phản thấp là ảnh mờ, khiến điểm giảm khoảng 0,01.',
           ['Với câu hỏi thứ ba, nhóm em so sánh ba cách xử lý ảnh trên cùng mô hình tham chiếu.',
            'Khi áp dụng một kỹ thuật cho mọi ảnh, gamma cho kết quả cao nhất nhưng chỉ tăng 0,001, chưa phân biệt được với việc để nguyên ảnh.',
            'Bộ chọn tăng 0,017, với khoảng tin cậy 95% từ 0,014 đến 0,020, và không làm giảm điểm trên ảnh sạch. Mức tăng này có ý nghĩa thống kê nhưng nhỏ.',
            'Để có mốc so sánh, nhóm em xét trường hợp biết trước kiểu ảnh hỏng và luôn chọn cách xử lý tốt nhất cho kiểu đó. Mốc này tăng 0,020, nên bộ chọn đạt khoảng 86% mức tăng của mốc.',
            'Bộ chọn cũng có trường hợp sai. Một số ảnh bóng đổ hoặc tương phản thấp bị nhận nhầm là ảnh mờ, khiến điểm ở các kiểu này giảm khoảng 0,01.',
            '<i>Nếu thầy hỏi đây có phải giới hạn tuyệt đối không:</i> không. Nếu dùng nhãn thật để chọn cách tốt nhất cho từng ảnh, macro F1 đạt 0,925. Mốc này không triển khai được vì cần biết trước đáp án, nhưng cho thấy về lý thuyết vẫn còn khả năng cải thiện.'],
           'sua', '11,13', ['Gộp hai slide, dùng số <b>test</b>.', 'Mỗi con số có câu giải thích.'], 'RQ3'))

SLIDES.append(slide(3, 'RQ2: so sánh hai hướng', 'So sánh hiệu quả của huấn luyện lại và xử lý ảnh',
           'Thay vì sửa ảnh, nếu cho mô hình học thêm với ảnh biến đổi thì mức tăng lớn gấp khoảng 2,6 đến 4 lần.',
           '    ' + bars([('Tăng cường suy giảm', .070, '+0,070 <small>0,898 → 0,968</small>', ''), ('TrivialAugment', .045, '+0,045 <small>0,898 → 0,943</small>', ''),
                       ('Bộ chọn (xử lý ảnh)', .017, '+0,017 <small>0,869 → 0,886</small>', 'gray')], 12500, 430, 'xl') + '''
    <div class="note">Trung bình 42 điều kiện, tập test. Mỗi hướng so với mô hình gốc của riêng nó; huấn luyện lại lấy trung bình 3 lần chạy.</div>''',
           'Tốt nhất là cho mô hình học trước đúng những kiểu ảnh hỏng sẽ gặp. Giữa kỳ nhóm báo cáo +0,096; khi so lại trong cùng cấu hình, con số đúng là <b>+0,070</b>.',
           ['Với câu hỏi thứ hai, cả hai phương án huấn luyện lại đều có mức tăng lớn hơn bộ chọn. TrivialAugment tăng 0,045, tăng cường suy giảm tăng 0,070, còn bộ chọn tăng 0,017.',
            'Mỗi phương án huấn luyện lại được chạy 3 lần. Nhóm em chỉ kết luận khi chênh lệch lớn hơn 2,5 lần độ lệch chuẩn giữa các lần chạy, và cả hai mức tăng đều đạt điều kiện này.',
            'Kết quả của tăng cường suy giảm được đo trên chính 14 kiểu đã dùng khi huấn luyện, nên đây là điều kiện thuận lợi cho phương án này. Trường hợp kiểu ảnh hỏng chưa học được trình bày ở slide sau.',
            'Nhóm em đính chính một số liệu giữa kỳ. Mức tăng 0,096 đã báo cáo được tính giữa hai mô hình khác cấu hình huấn luyện, và chỉ chạy một lần. Khi so sánh trong cùng cấu hình với 3 lần chạy, mức tăng là 0,070.',
            '<i>Nếu thầy hỏi vì sao có hai mốc 0,898 và 0,869:</i> đó là hai mô hình Swin-Tiny khác cấu hình huấn luyện, nên mỗi phương pháp chỉ được so với mốc của chính nó.'],
           'sua', '12,16,17,18', ['<b>+0,070</b> thay cho +0,096, có nói lý do.', 'Một biểu đồ, một kết luận.'], 'RQ2'))

SLIDES.append(slide(3, 'RQ4: kiểu ảnh hỏng mới', 'Khả năng tổng quát hóa với kiểu ảnh hỏng chưa học',
           'Ngoài thực tế luôn có những kiểu ảnh hỏng không lường trước. Nhóm thử 4 kiểu mà mô hình chưa từng học.',
           '''    <div class="two" style="grid-template-columns:1080px 1fr;align-items:center;gap:40px">
      <table class="kt"><tr><th style="width:420px">Mức tăng macro F1</th><th>TrivialAugment</th><th>Tăng cường suy giảm</th></tr>
      <tr><td>14 kiểu đã học</td><td>+0,045</td><td>+0,070</td></tr>
      <tr><td>4 kiểu chưa học</td><td>+0,030</td><td>+0,024 *</td></tr>
      <tr><td>Nếu bỏ tuyết ra</td><td>+0,040</td><td>+0,045</td></tr></table>
  ''' + tiles([('u_brightness', 'Độ sáng'), ('u_impulse', 'Nhiễu xung'), ('u_motion', 'Mờ chuyển động'), ('u_snow', '<span class="r">Tuyết</span>')], 2, 'gap:12px 16px;width:430px;margin:0 auto;font-size:28px') + '''
    </div>
    <div class="note">* Chưa đủ căn cứ để kết luận là tăng thật. Dòng cuối là phân tích thêm sau khi đã có kết quả.</div>''',
           'Huấn luyện lại vẫn có ích, nhưng mức tăng nhỏ hơn so với kiểu đã học. Tuyết không có ở vườn sầu riêng mà kéo điểm xuống nhiều; bỏ tuyết ra, cả hai cách đều tăng rõ.',
           ['Phần đầu của câu hỏi thứ tư xét 4 kiểu ảnh hỏng không có trong tăng cường suy giảm: độ sáng, nhiễu xung, mờ chuyển động và tuyết, lấy từ ImageNet-C.',
            'Mức tăng giảm xuống ở cả hai phương án. TrivialAugment tăng 0,030 và đạt ngưỡng kết luận. Tăng cường suy giảm tăng 0,024 nhưng chưa đạt ngưỡng, nên nhóm em chưa kết luận phương án này có hiệu quả trên cả 4 kiểu.',
            'Khi xét từng kiểu, ảnh tuyết có kết quả thấp nhất. Nếu bỏ tuyết, mức tăng lần lượt là 0,040 và 0,045. Đây là phân tích bổ sung sau khi đã có kết quả, không nằm trong kế hoạch ban đầu, nên chỉ có giá trị tham khảo. Kết quả chính vẫn là kết quả trên đủ 4 kiểu.',
            'Riêng bộ chọn chỉ có lợi rõ với mờ chuyển động, tăng 0,046, và làm giảm 0,010 với nhiễu xung.'],
           'moi', '14,15,16,36', ['Đo lại bằng bộ mới, 3 lần chạy, trên test.', 'Có cả số đủ 4 kiểu và số khi bỏ tuyết.'], 'RQ4'))

SLIDES.append(slide(3, 'RQ4: nguồn ảnh khác', 'Khả năng tổng quát hóa sang nguồn ảnh khác',
           'Phép thử khó hơn: lấy mô hình học từ DurianLDD chấm thẳng ảnh Mendeley, trên 4 lớp mà hai bộ cùng có.',
           '''    <div class="two" style="grid-template-columns:600px 1fr;gap:70px;align-items:center">
      <div><div class="big xxl" style="margin-bottom:0">0,969<br><span class="r">→ 0,756</span></div>macro F1 của mô hình gốc</div>
      <div class="col"><div class="sub">Macro F1 trên Mendeley: cách nào cũng quanh 0,75 đến 0,77</div>''' + bars(
               [('Để nguyên ảnh', .756, '0,756', 'gray'), ('Bộ chọn', .748, '0,748', 'gray'), ('Huấn luyện thường', .749, '0,749', 'gray'), ('TrivialAugment', .770, '0,770', 'gray'), ('Tăng cường suy giảm', .764, '0,764', 'gray')], 740, 400, 'gon') + '''</div>
    </div>''',
           'Chưa cách nào khắc phục được việc đổi nguồn ảnh. Tuy vậy, khi làm lại từ đầu trên Mendeley, thứ tự các cách vẫn như cũ và 4 trong 5 kỳ vọng ghi trước được lặp lại.',
           ['Phần thứ hai của câu hỏi này xét nguồn ảnh khác. Mô hình huấn luyện trên DurianLDD được đánh giá trực tiếp trên 1.676 ảnh Mendeley thuộc 4 lớp chung.',
            'Macro F1 của mô hình tham chiếu là 0,756, so với 0,969 trên validation của DurianLDD với cùng 4 lớp. Mức giảm này gồm cả ảnh hưởng của việc ảnh Mendeley đã được tách nền, và nhóm em chưa tách riêng được hai yếu tố.',
            'Không phương án nào khắc phục được mức giảm. Bộ chọn làm điểm giảm thêm 0,007, cho thấy các ngưỡng không còn phù hợp với nguồn ảnh mới. Hai phương án huấn luyện lại cao hơn mô hình huấn luyện thường 0,016 và 0,021, nhưng chưa đủ căn cứ kết luận.',
            'Nhóm em cũng huấn luyện và đánh giá lại toàn bộ quy trình trên Mendeley với 5 kỳ vọng ghi trước. Bốn kỳ vọng được lặp lại, kỳ vọng còn lại chỉ đúng một phần. Thứ tự các phương pháp giữ nguyên, nhưng phép kiểm tra này mới chạy một lần, nên mức độ bằng chứng yếu hơn kết quả trên DurianLDD.'],
           'moi', '', ['Kết quả mới hoàn toàn.'], 'RQ4'))

SLIDES.append(slide(4, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           'Grad-CAM tô đỏ vùng mô hình nhìn vào khi đoán. Ba hàng dưới đây đều là lá bị rầy, ảnh hỏng ở mức nặng.',
           '''    <div class="two" style="grid-template-columns:690px 1fr;gap:60px">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:690px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nhờ vậy mô hình đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị nhầm là ảnh mờ. Sau khi làm nét, mô hình nhìn sang cành cây và đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cách nào cũng đoán sai.</div></div>
    </div>''', '',
           ['Để phân tích các trường hợp bộ chọn xử lý đúng và sai, nhóm em dùng Grad-CAM. Vùng màu đỏ là vùng có ảnh hưởng lớn đến dự đoán.',
            'Ở hàng thứ nhất, ảnh phân giải thấp bị dự đoán sai. Sau khi làm nét, dự đoán đúng trở lại.',
            'Ở hàng thứ hai, ảnh tương phản thấp ban đầu được dự đoán đúng, nhưng bộ chọn nhận nhầm là ảnh mờ và làm nét. Sau đó, vùng chú ý chuyển sang cành phía sau và dự đoán bị sai.',
            'Ở hàng thứ ba, tương phản quá cao làm mất chi tiết, và cả bộ chọn lẫn mô hình huấn luyện lại đều dự đoán sai.',
            'Ba ví dụ này được chọn để minh họa, không đại diện cho toàn bộ tập test. Grad-CAM cũng chỉ định vị ở mức thô, nên nhóm em không dùng để kết luận về nguyên nhân.'],
           'moi', '22', ['Mỗi hàng có một câu giải thích đầy đủ.']))

SLIDES.append(slide(5, 'Kết luận', 'Kết luận và hướng phát triển',
           'Khi có điều kiện, nên huấn luyện lại mô hình. Bốn câu hỏi ban đầu được trả lời như sau.',
           '''    <div class="qs sm"><b>RQ1</b><span>Ảnh hỏng làm macro F1 giảm trung bình <b>0,093</b>, nặng nhất là nén JPEG và mờ.</span><b>RQ2</b><span>Huấn luyện lại tăng <b>0,070</b>, hơn hẳn xử lý ảnh chỉ tăng 0,017.</span><b>RQ3</b><span>Nên chọn cách xử lý theo từng ảnh, nhưng hướng này chỉ tăng được <b>khoảng 0,02</b>.</span><b>RQ4</b><span>Huấn luyện lại vẫn có ích với kiểu ảnh hỏng mới, nhưng <b class="r">chưa giúp được</b> khi đổi nguồn ảnh.</span></div>
    <div class="two" style="align-items:stretch"><div class="box"><h3>Hạn chế</h3>Ảnh hỏng đều do mô phỏng, và các cách khắc phục mới thử trên Swin-Tiny.</div><div class="box g"><h3>Hướng phát triển</h3>Thu thập ảnh thực địa, và kết hợp hai cách huấn luyện lại.</div></div>''', '',
           ['Tóm lại, ảnh hỏng làm macro F1 giảm trung bình 0,093. Huấn luyện lại có mức tăng cao nhất là 0,070, lớn hơn mức 0,017 của bộ chọn.',
            'Khi có thể huấn luyện lại, nhóm em đề xuất chọn hướng này. Nếu biết trước kiểu ảnh hỏng, tăng cường suy giảm là phương án phù hợp. Nếu không biết trước, TrivialAugment có căn cứ hơn, vì mức tăng trên các kiểu chưa học đã đạt ngưỡng kết luận.',
            'Khi phải giữ nguyên mô hình, bộ chọn là phương án có chi phí thấp, thêm tối đa khoảng 7 mili giây mỗi ảnh. Tuy nhiên, mức tăng nhỏ và các ngưỡng cần được hiệu chỉnh lại khi đổi nguồn ảnh.',
            'Đồ án có ba hạn chế chính. Ảnh hỏng đều là mô phỏng. Mô hình tham chiếu, bộ chọn và phép kiểm tra trên Mendeley mới chạy một lần. Các phương án khắc phục mới được thử trên Swin-Tiny. Ngoài ra, mức giảm khi đổi nguồn ảnh vẫn chưa được khắc phục.',
            'Hướng phát triển là thu thập ảnh thực địa có ghi thông tin vườn, cây và thiết bị chụp, đồng thời thử kết hợp hai phương án huấn luyện lại.'],
           'sua', '17,18,19,23', ['Gộp kết quả, kết luận, đóng góp và hạn chế.', 'Mỗi câu hỏi có một câu trả lời trọn vẹn.']))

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
SLIDES.append(slide(5, 'Tài liệu tham khảo', 'Tài liệu tham khảo', 'Bấm vào tên bài để mở. Danh sách đầy đủ nằm trong báo cáo.',
           '    <div id="refs">' + ''.join(f'<p>{authors}. {link(name, url)}. {venue}.</p>' for authors, name, url, venue in REFERENCES) + '</div>', '',
           ['Đây là các tài liệu chính được nhắc đến trong phần trình bày, gồm hai bộ dữ liệu, mô hình Swin Transformer, TrivialAugment, bộ chuẩn ImageNet-C và hai nghiên cứu liên quan. Danh sách đầy đủ nằm trong báo cáo.'],
           'sua', '20', ['Bỏ số thứ tự, tên bài là link mở được.']))

SLIDES.append(cover('Cảm ơn', 'Kết thúc', '''  <div class="thanks">
    <div>Cảm ơn thầy và các bạn đã lắng nghe</div>
    <p>Nhóm 6: Vũ Thị Ngọc Mai, Lê Hoàng Thái<br>Mã nguồn: github.com/meo225/durian-leaf-disease-robustness</p>
  </div>''',
           ['Phần trình bày của nhóm em đến đây là hết. Em cảm ơn thầy và các bạn đã lắng nghe. Nhóm em mong nhận được câu hỏi và góp ý.',
            '<b>Câu hỏi có thể gặp:</b>',
            '<b>Vì sao xử lý ảnh có mức tăng thấp?</b> Một kỹ thuật có lợi cho kiểu ảnh hỏng này có thể gây hại cho kiểu khác. Ngay cả khi biết trước kiểu ảnh hỏng, mức tăng cũng chỉ khoảng 0,02.',
            '<b>Vì sao không so trực tiếp 0,968 với 0,869?</b> Hai mô hình có cấu hình huấn luyện khác nhau. Mốc so sánh đúng của huấn luyện lại là 0,898.',
            '<b>Tập test có được dùng nhiều lần không?</b> Có. Trước lần đánh giá cuối, tập test đã được mở khi đo độ nhạy và khảo sát các kỹ thuật xử lý. Các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md, mục 3.4. Mô hình và các ngưỡng được chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.',
            '<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b> Có một phần. Danh sách kỹ thuật đưa vào bộ chọn dựa trên kết quả khảo sát ở tập test, còn các ngưỡng chỉ được chọn trên validation. Khi lặp lại trên Mendeley với cùng luật và ngưỡng, bộ chọn vẫn tăng 0,020.',
            '<b>Swin-Tiny có được chọn từ đầu không?</b> Không. Mô hình tham chiếu ban đầu là ConvNeXt-Tiny. Swin-Tiny được bổ sung sau, khi nhóm em đã có kết quả test của ConvNeXt-Tiny. Quyết định đổi chỉ dựa trên số liệu validation với 3 lần chạy.',
            '<b>Vì sao dùng ảnh tuyết?</b> Các kiểu này lấy từ bộ chuẩn có sẵn và được phân vào nhóm test theo một quy tắc cố định trước khi xem kết quả, để tránh chọn kiểu có lợi. Hạn chế là quy tắc đó không xét mức phù hợp với điều kiện vườn sầu riêng.'],
           'sua', '21', ['Đổi ảnh nền, thêm tên nhóm và đường dẫn mã nguồn.', 'Lời thuyết trình có thêm các câu hỏi dự kiến kèm trả lời.']))


def build():
    slides = ''.join(f'<!-- {number} -->\n{content}' for number, content in enumerate(SLIDES, 1))
    return (HERE / 'khung.html').read_text(encoding='utf-8').replace('{{SLIDES}}', slides)


if __name__ == '__main__':
    (HERE / 'index.html').write_text(build(), encoding='utf-8', newline='\n')
    print(f'{len(SLIDES)} slide')
