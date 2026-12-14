# BỘ LUẬT MA SÓI – MY WEREWOLF

**Bản đề xuất 1.0** · Luật chơi nhiều ngày/đêm · Dựa trên bộ dữ liệu 43 vai trò `werewolf_roles-v2.json`

> Đây là bộ luật đề xuất để sử dụng khi chơi Ma Sói ngoài đời hoặc làm nền tảng cho game online. Bộ vai trò có thể bao gồm nhân vật từ nhiều phiên bản và bản mở rộng khác nhau. Vì vậy, một số kỹ năng cần được thống nhất thêm trước khi bắt đầu ván.

---

# I. Tổng quan trò chơi

Ma Sói là trò chơi suy luận, che giấu danh tính và phối hợp theo phe. Mỗi người nhận một vai trò bí mật. Ban ngày, mọi người thảo luận và bỏ phiếu loại người bị nghi là Sói. Ban đêm, các vai trò có kỹ năng được Quản trò gọi dậy để thực hiện hành động.

Bộ luật này sử dụng mô hình **Ma Sói nhiều đêm**: người chơi bị loại sẽ rời khỏi các vòng chơi tiếp theo; trò chơi tiếp tục đến khi có phe chiến thắng.

## 1. Số người tham gia

- Người chơi: từ 6 người trở lên.
- Quản trò: 1 người, không thuộc phe nào và không tham gia bỏ phiếu.
- Nếu chơi online, hệ thống có thể đảm nhận vai trò Quản trò.
- Số lượng người chơi được tính là số người nhận bài, không tính Quản trò.

## 2. Các phe

| Phe | Mục tiêu |
|---|---|
| Dân làng | Tìm và loại toàn bộ Sói thuộc phe Sói |
| Ma sói | Sống sót đến khi đạt điều kiện thắng của phe Sói |
| Phe thứ ba | Hoàn thành điều kiện chiến thắng riêng của vai trò |
| Phe biến đổi | Có thể thay đổi phe trong quá trình chơi |

Phe biến đổi không phải một phe chiến thắng thống nhất. Ví dụ:

- **Nửa người nửa sói:** ban đầu theo Dân; sau khi bị Sói cắn thì gia nhập Sói.
- **Đứa trẻ hoang dã:** gia nhập Sói nếu người mẫu bị loại.
- **Cặp đôi do Cupid ghép:** có thể trở thành phe thứ ba nếu hai người thuộc hai phe đối địch.
- **Ảnh tử:** có thể thay đổi vai trò khi người được chọn chết.

## 3. Điều kiện chiến thắng

### Phe Dân làng

- Tất cả Ma sói thuộc phe Sói bị loại.
- Nếu không còn Sói trong làng, Dân làng thắng, trừ khi một điều kiện thắng độc lập khác được kích hoạt theo luật vai trò.

### Phe Sói

- Số Sói còn sống bằng hoặc lớn hơn số người không thuộc phe Sói còn sống.
- Hoặc đạt điều kiện thắng riêng được quy định cho một biến thể cụ thể.

Ví dụ: còn 2 Sói và 2 người không thuộc phe Sói thì Sói thắng theo luật cân bằng này.

### Phe thứ ba

- **Người thổi sáo:** tất cả người chơi còn sống khác đều bị thôi miên.
- **Sói trắng:** trở thành người duy nhất còn sống.
- **Thiên sứ:** đạt điều kiện đặc biệt ngay vòng đầu tiên.
- **Thành viên giáo phái:** toàn bộ thành viên nhóm đối địch bị loại.

Khi có nhiều điều kiện thắng xảy ra đồng thời, Quản trò cần áp dụng luật ưu tiên đã công bố trước ván. Đề xuất: kiểm tra điều kiện thắng độc lập của phe thứ ba trước, sau đó kiểm tra Dân làng và Sói.

---

# II. Chuẩn bị và bắt đầu ván

1. Chọn một Quản trò.
2. Chọn số lượng Sói dựa theo tổng người chơi.
3. Chọn các vai trò đặc biệt phù hợp.
4. Chuẩn bị đúng số lá bài bằng số người chơi.
5. Xáo bài và phát mỗi người một lá úp.
6. Mỗi người xem vai trò của mình nhưng không tiết lộ.
7. Quản trò thông báo bắt đầu đêm đầu tiên.

**Nguyên tắc:** Không nên đưa tất cả 43 vai trò vào một ván. Nhiều kỹ năng đặc biệt có thể khiến trò chơi mất cân bằng, kéo dài và khó điều hành.

---

# III. Luật ban đêm và ban ngày

## 1. Quy tắc ban đêm

- Tất cả người chơi nhắm mắt khi Quản trò thông báo đêm xuống.
- Chỉ người được gọi mới được mở mắt.
- Người chơi không được nói chuyện, tạo tín hiệu hoặc cố tình gây tiếng động để tiết lộ vai trò.
- Người chơi thực hiện hành động bằng cách chỉ tay hoặc dùng giao diện riêng.
- Sau khi hoàn thành hành động, người chơi nhắm mắt lại.
- Quản trò không được để lộ thông tin ngoài kết quả mà vai trò có quyền biết.

## 2. Quy tắc ban ngày

Khi trời sáng:

1. Quản trò công bố người chết trong đêm.
2. Thực hiện các hiệu ứng chết dây chuyền.
3. Công bố những thông tin công khai theo luật.
4. Người chơi còn sống thảo luận.
5. Người chơi có thể đề cử người bị nghi ngờ.
6. Tiến hành bỏ phiếu.
7. Người có số phiếu cao nhất bị loại.
8. Nếu hòa phiếu, áp dụng quy tắc hòa đã thống nhất trước ván.
9. Nếu trò chơi chưa kết thúc, chuyển sang đêm tiếp theo.

## 3. Quy tắc bỏ phiếu đề xuất

- Mỗi người sống có một phiếu.
- Không được tự bỏ phiếu cho mình.
- Người nhận nhiều phiếu nhất bị treo cổ.
- Nếu hòa phiếu, các ứng viên hòa phiếu được tranh luận và bỏ phiếu lại một lần.
- Nếu vẫn hòa, không ai bị loại, trừ khi Người thế thân có mặt và hiệu ứng của vai trò được kích hoạt.
- Cảnh sát trưởng có phiếu tính bằng hai phiếu và có quyền quyết định khi hòa.
- Người đã chết không được nói, biểu quyết hoặc tác động đến người còn sống.

Các biến thể bỏ phiếu, tiết lộ vai trò và xử lý hòa phiếu cần được công bố trước khi bắt đầu ván.

---

# IV. Số lượng Ma sói theo số người chơi

Một hướng dẫn cơ bản của Ultimate Werewolf đề xuất 1 Sói cho 6–8 người, 2 Sói cho 9–11 người và 3 Sói cho 12–15 người. Dựa trên mốc đó, bảng dưới đây mở rộng theo tỷ lệ gần 1 Sói trên 4 người.

| Người chơi | Số Sói | Số người còn lại |
|---:|---:|---:|
| 6–8 | 1 | 5–7 |
| 9–11 | 2 | 7–9 |
| 12–15 | 3 | 9–12 |
| 16–19 | 4 | 12–15 |
| 20–23 | 5 | 15–18 |
| 24–27 | 6 | 18–21 |
| 28–31 | 7 | 21–24 |

> Các mốc từ 16 người trở lên là đề xuất mở rộng theo tỷ lệ gần 1 Sói trên 4 người, không phải bảng chính thức của nhà phát hành.

## 1. Điều chỉnh khi có Sói đặc biệt

| Vai trò | Có tính vào số lượng Sói không? |
|---|---|
| Sói thường | Có |
| Sói lớn xấu xa | Có |
| Người cha của sói | Có |
| Sói lửa | Có |
| Sói trắng | Tách riêng vì thuộc phe thứ ba |
| Nửa người nửa sói đã biến đổi | Có |
| Đứa trẻ hoang dã đã biến đổi | Có |
| Sói do hiệu ứng lây nhiễm | Có |

**Ví dụ:** Ván có 12 người, sử dụng 3 Sói gồm 1 Sói thường, 1 Sói lớn và 1 Sói lửa. Nếu một Nửa người nửa sói chuyển phe thì số Sói sống tăng thêm một.

Không nên thêm Sói trắng vào số Sói cơ bản mà không tính lại cân bằng, vì đây là phe thứ ba có mục tiêu riêng.

---

# V. Thứ tự gọi vai trò trong đêm

Đây là phần quan trọng đối với Quản trò hoặc hệ thống game online.

Không nên gọi vai trò theo thứ tự tên trên bộ bài. Cần gọi theo **quan hệ phụ thuộc giữa các kỹ năng**:

- Vai trò cần chọn mục tiêu ban đầu phải được gọi trước.
- Vai trò cần biết kết quả của Sói phải được gọi sau Sói.
- Vai trò có thể thay đổi kết quả tấn công phải được xử lý trước khi công bố người chết.
- Vai trò có hiệu ứng cuối đêm phải được gọi gần cuối.
- Vai trò chỉ có hiệu ứng ban ngày không cần thức dậy.

Thứ tự dưới đây là thứ tự đề xuất riêng cho bộ vai trò này; một số vai trò có thể cần điều chỉnh theo mô tả chính xác trên thẻ.

## A. Đêm đầu tiên

| Thứ tự | Vai trò | Hành động | Vì sao gọi ở đây? |
|---:|---|---|---|
| 1 | Ăn trộm | Xem hai lá dư và chọn vai trò | Xác định vai trò mà người chơi sẽ sử dụng trong ván |
| 2 | Cupid | Chọn hai người yêu nhau | Phải xác định cặp đôi trước khi xảy ra cái chết đầu tiên |
| 3 | Hai chị em | Nhận mặt nhau | Xác lập quan hệ đồng minh ban đầu |
| 4 | Ba anh em | Nhận mặt nhau | Tương tự Hai chị em |
| 5 | Đứa trẻ hoang dã | Chọn người hình mẫu | Phải chọn trước khi người đó có thể bị loại |
| 6 | Ảnh tử | Chọn người được liên kết | Xác lập điều kiện chuyển vai trò |
| 7 | Kẻ báo thù | Chọn phe Dân hoặc Sói | Xác định điều kiện trả thù |
| 8 | Thẩm phán lắp bắp | Thống nhất ám hiệu với Quản trò | Chuẩn bị khả năng mở lượt bỏ phiếu thứ hai |
| 9 | Những người thuộc cặp đôi | Mở mắt nhận mặt nhau | Biết người yêu của mình trước khi ván diễn ra |

Sau đó, chuyển sang thứ tự đêm thông thường.

**Lưu ý:** Nếu Ăn trộm chọn được một vai trò có hành động trong đêm, hãy xử lý hành động đó theo thứ tự của vai trò tương ứng, trừ khi luật riêng của vai trò quy định khác. Hai lá dư không được chia cho người khác.

## B. Đêm thông thường

| Thứ tự | Vai trò | Hành động |
|---:|---|---|
| 1 | Nguyệt Nữ | Chọn người bị vô hiệu hóa kỹ năng trong đêm |
| 2 | Bảo vệ | Chọn một người để bảo vệ |
| 3 | Sói thường và các Sói khác | Thống nhất nạn nhân |
| 4 | Sói lớn xấu xa | Nếu còn đủ điều kiện, chọn thêm nạn nhân |
| 5 | Sói trắng | Nếu đến lượt hoạt động riêng, chọn giết một Sói |
| 6 | Người múa rối | Nếu đã dùng năng lực, chuyển hướng mục tiêu Sói |
| 7 | Kẻ đốt nhà | Chọn nhà để đốt |
| 8 | Sói lửa | Nếu đủ điều kiện, chọn người mất năng lực |
| 9 | Phù thủy | Nhận thông tin nạn nhân và chọn dùng thuốc |
| 10 | Dược sĩ | Có thể dùng thuốc hồi phục hoặc thuốc mê |
| 11 | Tiên tri | Soi một người |
| 12 | Cáo | Chọn nhóm ba người liền kề |
| 13 | Người thổi sáo | Thôi miên hai người |
| 14 | Thầy thôi miên | Chọn người bị mê hoặc |
| 15 | Bà đồng | Chọn câu hỏi và người được chỉ định |
| 16 | Người gọi hồn | Nhận tín hiệu từ người chết gần nhất |
| 17 | Con quạ | Đánh dấu người chịu thêm hai phiếu |
| 18 | Diễn viên | Thực hiện kỹ năng của lá đã chọn nếu đến lượt của lá đó |

### Các quy tắc bổ sung cho thứ tự này

- Sói thường, Sói lớn và Người cha của sói cùng tham gia bước quyết định của bầy Sói. Người cha có thể chọn lây nhiễm thay cho việc giết theo giới hạn một lần.
- Sói lớn chỉ thực hiện lần tấn công thêm khi điều kiện trong thẻ còn hiệu lực.
- Sói trắng chỉ thực hiện lượt riêng theo chu kỳ hai đêm và có thể giết một Sói khác.
- Phù thủy cần được gọi sau Sói để biết ai bị nhắm đến.
- Dược sĩ cần được gọi sau Phù thủy để biết có ai bị đầu độc, nếu luật thẻ yêu cầu thông tin đó.
- Con quạ cần được xử lý trước khi công bố kết quả bỏ phiếu ngày hôm sau.
- Diễn viên sử dụng thời điểm hành động của vai trò mà mình đã chọn, không nhất thiết phải được gọi ở cuối đêm. Bảng trên chỉ là vị trí nhắc nhở khi Quản trò quản lý vai trò.

## C. Những vai trò không cần được gọi dậy

Các vai trò dưới đây có kỹ năng thụ động, chỉ hoạt động khi có sự kiện xảy ra hoặc chỉ dùng vào ban ngày.

| Nhóm | Vai trò |
|---|---|
| Không có hành động đêm | Dân làng |
| Phản ứng khi bị loại | Thợ săn |
| Phản ứng khi bị Sói cắn | Nửa người nửa sói, Hiệp sĩ kiếm gỉ |
| Phản ứng khi chết hoặc bị bỏ phiếu | Thằng ngốc, Già làng, Người thế thân |
| Phản ứng theo điều kiện | Thiên sứ, Người thuần phục gấu |
| Kỹ năng ban ngày | Kị sĩ, Sát thủ |
| Vai trò công khai | Cảnh sát trưởng, Cảnh sát |
| Kỹ năng trước khi lật bài | Người đầy tớ tận tụy |
| Điều kiện phe | Thành viên giáo phái |

Một số vai trò có hành động chỉ trong đêm đầu như Đứa trẻ hoang dã, Ảnh tử, Cupid và Ăn trộm. Sau khi hoàn thành hành động đầu tiên, không gọi lại nếu thẻ không có kỹ năng hàng đêm.

## D. Vì sao không gọi Sói sau Phù thủy?

Ví dụ:

- Sói chọn A.
- Phù thủy có thuốc cứu và thuốc độc.
- Phù thủy cần biết ai là mục tiêu của Sói.

Nếu gọi Phù thủy trước Sói, Quản trò chưa thể cho biết nạn nhân của đêm đó. Vì vậy, thứ tự phải là:

1. **Bảo vệ** chọn người bảo vệ.
2. **Sói** chọn nạn nhân.
3. **Phù thủy** nhận thông tin và sử dụng thuốc.
4. **Quản trò** tổng hợp kết quả và công bố buổi sáng.

Bảo vệ được gọi trước Sói để xác định mục tiêu bảo vệ. Phù thủy được gọi sau Sói để có thông tin nạn nhân. Cách gọi này giúp Quản trò xử lý các hiệu ứng cứu, độc và miễn nhiễm nhất quán.

## E. Thứ tự xử lý khi trời sáng

Không phải mọi người bị nhắm đến đều chắc chắn chết. Quản trò nên giải quyết theo thứ tự:

1. Xác định mục tiêu của Sói.
2. Áp dụng khả năng bảo vệ.
3. Áp dụng hiệu ứng chuyển hướng của Người múa rối và Kẻ đốt nhà.
4. Áp dụng thuốc cứu và thuốc độc của Phù thủy.
5. Áp dụng hiệu ứng hồi phục của Dược sĩ.
6. Áp dụng khả năng chuyển phe của Nửa người nửa sói.
7. Xử lý các hiệu ứng trả thù hoặc chết thay.
8. Xử lý cặp đôi yêu nhau nếu một người chết.
9. Cập nhật trạng thái sống/chết và số lượng của từng phe.
10. Công bố kết quả.

Đây là thứ tự xử lý đề xuất cho phiên bản này. Nó cần được cố định trong luật trước khi bắt đầu ván để tránh việc Quản trò tùy tiện thay đổi kết quả.

---

# VI. Luật riêng của 43 vai trò

Phần này tổng hợp cách áp dụng vai trò theo mô tả đã có trong bộ dữ liệu và các quy tắc đề xuất để dễ điều hành. Những chi tiết chưa rõ trên thẻ cần được xác nhận trước khi dùng.

## 1. Nhóm Dân làng

| Vai trò | Quy tắc áp dụng |
|---|---|
| Dân làng | Không có kỹ năng; dùng suy luận và bỏ phiếu |
| Tiên tri | Mỗi đêm soi một người; Quản trò trả lời người đó có phải Sói hay không |
| Bảo vệ | Mỗi đêm bảo vệ một người; không bảo vệ cùng người hai đêm liên tiếp; có thể tự bảo vệ nếu luật bàn cho phép |
| Thợ săn | Khi chết, chọn một người còn sống để chết theo |
| Phù thủy | Có một thuốc cứu và một thuốc độc; mỗi lọ dùng một lần |
| Cô bé | Có thể hé mắt trong lượt Sói; nếu bị phát hiện, áp dụng luật đặc biệt đã công bố trước |
| Thằng ngốc | Nếu bị treo cổ thì lật bài và sống tiếp nhưng mất quyền bỏ phiếu |
| Già làng | Chịu được một lần Sói cắn; lần thứ hai mới chết |
| Người thế thân | Nếu kết quả bỏ phiếu hòa, bị loại thay |
| Hai chị em | Đêm đầu nhận mặt nhau |
| Ba anh em | Đêm đầu nhận mặt nhau |
| Thẩm phán lắp bắp | Một lần trong ván có thể mở lượt bỏ phiếu thứ hai bằng ám hiệu |
| Hiệp sĩ kiếm gỉ | Nếu chết do Sói, Sói đầu tiên bên trái bị hiệu ứng độc và chết vào đêm tiếp theo |
| Cáo | Chọn ba người liền kề; nếu có Sói thì giữ kỹ năng, nếu không thì mất kỹ năng |
| Người thuần phục gấu | Buổi sáng báo hiệu nếu một trong hai người cạnh mình là Sói |
| Bà đồng | Dùng thẻ Gọi hồn để đặt câu hỏi cho người chết đầu tiên |
| Nguyệt Nữ | Mỗi đêm chọn một người vô hiệu hóa kỹ năng, trừ các kỹ năng được miễn |
| Thầy thôi miên | Chọn một người; nếu mình chết trong đêm, người đó chết thay |
| Dược sĩ | Có thuốc mê và thuốc hồi phục, mỗi loại dùng một lần |
| Người múa rối | Một lần chuyển hướng mục tiêu Sói |
| Kị sĩ | Ban ngày lật bài và thử thách một người; nếu người đó là Sói thì Sói chết, nếu không thì Kị sĩ chết |
| Người gọi hồn | Người chết gần nhất chỉ tay vào người họ nghi ngờ |
| Kẻ đốt nhà | Chỉ dùng trong biến thể có nhà; có thể làm thay đổi kết quả Sói tấn công |

## 2. Nhóm Sói

| Vai trò | Quy tắc áp dụng |
|---|---|
| Sói thường | Tham gia chọn nạn nhân mỗi đêm |
| Sói lớn xấu xa | Có thêm một lần tấn công nếu chưa có Sói nào bị loại |
| Người cha của sói | Một lần trong ván có thể lây nhiễm thay vì giết |
| Sói lửa | Khi đủ điều kiện, làm một người mất kỹ năng đặc biệt |
| Sói trắng | Tham gia lượt chọn nạn nhân chung, sau đó có lượt riêng theo chu kỳ để giết Sói khác |

**Quy tắc quan trọng:** Sói lớn, Người cha của sói và Sói lửa vẫn thuộc phe Sói. Sói trắng thuộc phe thứ ba nên không được tính vào số Sói dùng để xác định điều kiện thắng của bầy Sói, trừ khi người chơi thống nhất một biến thể khác.

## 3. Nhóm phe thứ ba

| Vai trò | Điều kiện thắng |
|---|---|
| Sói trắng | Là người duy nhất còn sống |
| Người thổi sáo | Tất cả người chơi còn sống khác đều bị thôi miên |
| Thiên sứ | Bị treo cổ ngày đầu hoặc bị Sói cắn chết đêm đầu |
| Thành viên giáo phái | Loại hết người thuộc nhóm đối địch |

## 4. Nhóm biến đổi phe và vai trò

| Vai trò | Quy tắc áp dụng |
|---|---|
| Ăn trộm | Chọn một trong hai lá bài dư vào đêm đầu |
| Nửa người nửa sói | Bị Sói cắn thì chuyển sang phe Sói thay vì chết |
| Đứa trẻ hoang dã | Người mẫu bị loại thì chuyển sang phe Sói |
| Người đầy tớ tận tụy | Trước khi nạn nhân bị treo cổ lật bài, có thể đổi vai trò với người đó |
| Ảnh tử | Chọn một người; nếu người đó chết thì nhận vai trò của họ |
| Kẻ báo thù | Chọn phe từ đầu và có quyền trả thù khi chết |
| Cupid | Ghép hai người thành cặp đôi; nếu hai người khác phe thì có thể tạo phe thứ ba |
| Diễn viên | Chọn một trong ba lá chức năng được đặt sẵn và sử dụng trong thời gian quy định |

## 5. Nhóm vai trò bổ sung

| Vai trò | Quy tắc áp dụng |
|---|---|
| Cảnh sát trưởng | Do làng bầu; phiếu tính hai và quyết định khi hòa; khi chết chuyển quyền |
| Cảnh sát | Chỉ dùng khi chơi cùng bộ bài Sự kiện của bản Trăng Non |

### Các biến thể cần bật riêng

- **Kẻ đốt nhà** cần có cơ chế nhà của bản The Village.
- **Bà đồng** cần có bộ thẻ Gọi hồn của bản Trăng Non.
- **Cảnh sát** cần có bộ thẻ Sự kiện.
- **Diễn viên** cần chuẩn bị ba lá kỹ năng trước khi chia bài.

Những vai trò này không nên được bật nếu game chưa triển khai đủ thành phần cần thiết.

---

# VII. Các trường hợp xung đột phải có luật xử lý

Đây là phần cần có quy tắc chính thức vì các vai trò có thể có kỹ năng chồng chéo.

| Tình huống | Cách xử lý đề xuất |
|---|---|
| Sói cắn người được Bảo vệ | Người đó không chết |
| Sói cắn người được Phù thủy cứu | Người đó sống |
| Bảo vệ và Phù thủy cùng cứu một người | Người đó sống, không mất thêm mạng |
| Phù thủy cứu và độc cùng đêm | Cho phép nếu cả hai lọ chưa dùng |
| Sói cắn Nửa người nửa sói | Người đó đổi phe, không chết |
| Sói cắn Già làng lần đầu | Già làng sống |
| Sói cắn Già làng lần thứ hai | Già làng chết |
| Một người yêu chết | Người còn lại chết theo |
| Thợ săn chết | Thợ săn chọn người chết theo |
| Người thế thân gặp hòa phiếu | Người thế thân bị loại thay |
| Thằng ngốc bị treo cổ | Sống, mất quyền bỏ phiếu |
| Người đầy tớ tận tụy đổi vai trò | Người đó tiếp tục chơi bằng vai trò mới |
| Sói trắng giết Sói | Cập nhật số lượng Sói còn sống trước khi kiểm tra thắng |
| Đứa trẻ hoang dã mất người mẫu | Chuyển sang phe Sói |
| Người múa rối đổi mục tiêu | Tính mục tiêu sau khi chuyển hướng |

## Các quy tắc nên chốt trước ván

### Quy tắc 1 – Một người chỉ chết một lần

Nếu một người đồng thời bị nhiều kỹ năng nhắm tới, chỉ xử lý một lần chết. Các hiệu ứng chết dây chuyền vẫn được kích hoạt theo quy tắc riêng.

### Quy tắc 2 – Chuyển phe không đồng nghĩa với đổi lá bài

Nửa người nửa sói bị cắn sẽ đổi phe nhưng vẫn giữ vai trò ban đầu. Đứa trẻ hoang dã cũng vậy. Người chơi không được tự ý xem hoặc đổi lá bài.

### Quy tắc 3 – Người chết không sử dụng kỹ năng chủ động nữa

Ngoại lệ là những kỹ năng đã được kích hoạt trước khi chết hoặc kỹ năng được thẻ ghi rõ là xảy ra khi chết, chẳng hạn Thợ săn và Kẻ báo thù.

### Quy tắc 4 – Kỹ năng vô hiệu hóa

Nếu Nguyệt Nữ chọn một người, người đó mất kỹ năng đêm theo phạm vi quy định trên thẻ. Các kỹ năng thụ động và kỹ năng ban ngày không bị vô hiệu hóa nếu thẻ không nói rõ.

### Quy tắc 5 – Già làng chết bởi phe Dân

Nếu Già làng bị loại bởi treo cổ, Thợ săn hoặc Phù thủy, toàn bộ kỹ năng đặc biệt của Dân làng bị mất theo mô tả của thẻ. Nên thống nhất trước rằng hiệu ứng này không xóa vai trò công khai của Cảnh sát trưởng.

### Quy tắc 6 – Không công bố thông tin bí mật

Quản trò chỉ công bố kết quả mà cả làng được phép biết. Không tiết lộ ai đã bảo vệ, ai đã dùng thuốc, ai đã soi ai hoặc ai đã bị thôi miên.

---

# VIII. Cách chia vai trò để trò chơi cân bằng

Có 43 vai trò không có nghĩa là phải sử dụng hết 43 vai trò trong một ván. Đề xuất chia thành ba cấp độ.

## Cấp độ 1 – Người mới

| Số người | Vai trò đề xuất |
|---:|---|
| 6–8 | Sói, Dân làng, Tiên tri, Bảo vệ |
| 9–11 | 2 Sói, Tiên tri, Bảo vệ, Phù thủy, Thợ săn |
| 12–15 | 3 Sói, Tiên tri, Bảo vệ, Phù thủy, Thợ săn, Cupid |

Mục tiêu: Người chơi học được cách suy luận, nhận biết thông tin và bỏ phiếu.

## Cấp độ 2 – Người chơi đã quen

Có thể thêm:

- Cảnh sát trưởng.
- Cô bé.
- Cáo.
- Người thuần phục gấu.
- Già làng.
- Người thế thân.
- Người thổi sáo.

Mục tiêu: Tạo thêm thông tin, khả năng bảo vệ và phe độc lập.

## Cấp độ 3 – Nâng cao

Có thể thêm:

- Sói lớn xấu xa.
- Sói trắng.
- Người cha của sói.
- Sói lửa.
- Nguyệt Nữ.
- Người múa rối.
- Đứa trẻ hoang dã.
- Ảnh tử.
- Người đầy tớ tận tụy.
- Kẻ báo thù.

Mục tiêu: Tạo ra những tình huống thay đổi phe, phản bội và chiến thắng độc lập.

**Lưu ý cân bằng:** Không nên đồng thời đưa quá nhiều vai trò có thể giết người vào một ván. Ví dụ, Sói lớn, Phù thủy, Thợ săn, Kị sĩ và Sói trắng cùng xuất hiện có thể khiến người chơi bị loại quá nhanh.

---

# IX. Các quy tắc nâng cao nên bổ sung

## 1. Quy tắc tiết lộ vai trò

Đề xuất chế độ mặc định:

- Người bị loại công khai lá bài nhân vật.
- Người chơi còn sống không được công khai xem lá bài của nhau.
- Người đã chết không được tiết lộ thông tin riêng trong đêm.

Có thể bổ sung chế độ ẩn vai trò: khi chết, Quản trò chỉ công bố người đó đã chết mà không tiết lộ vai trò.

## 2. Quy tắc Cảnh sát trưởng

Đề xuất tổ chức bầu Cảnh sát trưởng vào ngày đầu tiên:

1. Người chơi tự nguyện ứng cử.
2. Các ứng viên phát biểu.
3. Mọi người bỏ phiếu.
4. Người có số phiếu cao nhất trở thành Cảnh sát trưởng.
5. Nếu hòa, bỏ phiếu lại giữa các ứng viên hòa.

Cảnh sát trưởng có thể chuyển chức vụ cho người còn sống khi bị loại.

## 3. Quy tắc thời gian

| Giai đoạn | Thời gian đề xuất |
|---|---:|
| Nhận vai trò | 30 giây |
| Đêm đầu | 2–3 phút |
| Đêm thường | 1–2 phút |
| Thảo luận ban ngày | 3–5 phút |
| Bảo vệ quan điểm | 30–60 giây |
| Bỏ phiếu | 30 giây |

Đây là thời gian tham khảo, có thể tăng cho bàn đông người.

## 4. Quy tắc Quản trò

Quản trò phải:

- Không thiên vị phe nào.
- Không để giọng nói hoặc hành động vô tình tiết lộ thông tin.
- Ghi lại tất cả mục tiêu được chọn.
- Ghi lại số lần sử dụng kỹ năng.
- Ghi lại các lần chuyển phe.
- Kiểm tra điều kiện thắng sau mỗi sự kiện làm thay đổi trạng thái người chơi.
- Không tự thay đổi luật giữa ván.

---

# X. Gợi ý thiết kế hệ thống game online từ bộ luật này

Với bộ 43 vai trò, không nên viết riêng từng trường hợp vào code xử lý trò chơi. Nên thiết kế theo hướng **Role Engine + Night Action Engine**.

## 1. Chia kỹ năng thành các loại

| Loại kỹ năng | Ví dụ |
|---|---|
| Passive | Già làng, Người thuần phục gấu |
| First Night | Cupid, Ăn trộm, Đứa trẻ hoang dã |
| Night Action | Tiên tri, Bảo vệ, Phù thủy |
| Day Action | Kị sĩ, Cảnh sát |
| On Death | Thợ săn, Kẻ báo thù |
| Transformation | Nửa người nửa sói, Ảnh tử |
| Voting | Cảnh sát trưởng, Con quạ, Thằng ngốc |
| Independent Win | Sói trắng, Người thổi sáo, Thiên sứ |

## 2. Trạng thái của người chơi

Ví dụ cấu trúc dữ liệu:

```json
{
  "player_id": "P01",
  "role": "seer",
  "faction": "village",
  "is_alive": true,
  "is_silenced": false,
  "is_hypnotized": false,
  "is_in_love": false,
  "used_abilities": [],
  "temporary_effects": []
}
```

Đây là ví dụ minh họa; khi triển khai thực tế cần điều chỉnh các trường theo mô hình dữ liệu của game.

## 3. Chu trình xử lý ván

```mermaid
flowchart TD
    A[Lobby: Chọn người chơi và vai trò] --> B[Assign Roles: Phân vai và xác định phe]
    B --> C[Night Phase: Gọi vai trò, thu thập hành động]
    C --> D[Resolution Engine: Xử lý bảo vệ, tấn công, cứu, độc và chuyển phe]
    D --> E[Day Phase: Công bố kết quả, thảo luận và bỏ phiếu]
    E --> F[Win Check: Kiểm tra điều kiện thắng]
    F -->|Chưa kết thúc| C
    F -->|Đã có phe thắng| G[Game Over]
```

## 4. Các chức năng nên có

- Lobby tạo phòng bằng mã.
- Chủ phòng chọn số người và bộ vai trò.
- Tự động kiểm tra số lượng Sói.
- Giao vai trò ngẫu nhiên.
- Giao diện riêng cho từng người vào ban đêm.
- Hệ thống đếm thời gian.
- Bảng lịch sử sự kiện.
- Hệ thống kiểm tra điều kiện thắng.
- Quản trò có quyền xử lý tình huống đặc biệt.
- Hệ thống lưu trạng thái phòng để người chơi không mất kết nối làm hỏng ván.

## 5. Những hệ thống nên bổ sung

### Night Log – Nhật ký đêm

Ghi lại từng hành động theo thứ tự, chẳng hạn Sói chọn ai, Bảo vệ chọn ai, Phù thủy dùng thuốc nào. Chỉ Quản trò được xem đầy đủ.

### Action Validation – Kiểm tra hành động

Không cho người chết thực hiện kỹ năng, không cho dùng thuốc đã hết, không cho Bảo vệ chọn cùng người hai đêm liên tiếp.

### Faction Manager – Quản lý phe

Phe có thể thay đổi giữa ván. Không nên lưu phe cố định theo vai trò ban đầu.

### Turn Manager – Quản lý lượt

Xử lý thứ tự gọi, bỏ qua vai trò đã chết, kỹ năng đã dùng và kỹ năng chỉ hoạt động trong đêm đầu.

### Balance Checker – Kiểm tra cân bằng

Cảnh báo khi một ván có quá nhiều kỹ năng giết, quá ít kỹ năng thông tin hoặc số Sói vượt mức đề xuất.

---

# XI. Những điểm cần chốt trước khi biến bộ luật thành luật chính thức

Một số vai trò có mô tả chưa đủ để xác định mọi tình huống. Đề xuất giữ chúng ở chế độ biến thể cho đến khi thống nhất:

1. **Cô bé:** Nếu Sói phát hiện cô bé, có được đổi mục tiêu tấn công ngay trong đêm không?
2. **Người múa rối:** Có được chuyển mục tiêu sang Sói khác không, và nếu có thì có khiến cả bầy Sói bị lộ thông tin không?
3. **Phù thủy:** Có được dùng hai lọ cùng đêm và có được cứu chính mình không?
4. **Sói trắng:** Có được tính vào số lượng người cần đạt điều kiện thắng riêng ngay từ đầu hay không?
5. **Già làng:** Khi mất toàn bộ kỹ năng của Dân làng, các hiệu ứng đã kích hoạt trước đó có bị hủy không?
6. **Người đầy tớ tận tụy:** Nếu tráo với Sói, có lập tức biết danh tính các Sói khác hay không?
7. **Ảnh tử:** Nếu người được chọn là vai trò có kỹ năng đã dùng hết, Ảnh tử có nhận trạng thái kỹ năng đã dùng hay không?
8. **Nguyệt Nữ:** Nếu chọn Sói, có vô hiệu hóa hành động cắn của cả bầy hay chỉ vô hiệu hóa một người?

Đây là những câu hỏi cần chốt trong luật riêng của game, không nên để Quản trò tự suy diễn giữa ván.

---

# XII. Tài liệu tham khảo và ghi chú nguồn

## Nguồn vai trò

- `werewolf_roles-v2.json`: bộ dữ liệu 43 vai trò được dùng làm cơ sở xây dựng phần vai trò.
- Các mô tả kỹ năng trong tài liệu này cần được đối chiếu lại với nội dung đầy đủ của từng thẻ trước khi phát hành luật chính thức.

## Nguồn luật tham khảo

- **Ultimate Werewolf – Rulebook:** tham khảo cấu trúc trò chơi nhiều ngày/đêm, cách chia bài, vai trò Quản trò, bỏ phiếu và điều kiện thắng.
- **One Night Ultimate Werewolf – Rulebook / Night Order:** tham khảo nguyên tắc sắp xếp lượt gọi và xử lý kỹ năng phụ thuộc nhau.

> Các bảng số lượng Sói mở rộng, thứ tự gọi vai trò tùy chỉnh, cách xử lý xung đột và kiến trúc game online trong tài liệu này là đề xuất thiết kế, không phải toàn bộ đều là luật chính thức của một nhà phát hành.

---

# Kết luận

Bộ 43 vai trò đủ để xây dựng một game Ma Sói có nhiều chế độ chơi. Tuy nhiên, nên dùng bộ luật nền tảng trước, sau đó mới mở rộng các vai trò đặc biệt.

Đặc biệt, nếu triển khai thành game online, hãy tách `Night Order`, `Action Resolution` và `Win Condition` thành ba hệ thống riêng. Như vậy, khi thêm vai trò mới, bạn sẽ không phải sửa toàn bộ logic trò chơi.
