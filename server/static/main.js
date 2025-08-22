document.addEventListener('DOMContentLoaded', function() {
    const reportContainer = document.getElementById('report-container');

    console.log('正在獲取每日報告...');

    // 使用 fetch API 從我們的後端獲取數據
    fetch('/api/daily_report')
        .then(response => {
            if (!response.ok) {
                // 如果伺服器回應錯誤（例如 404 或 500），則拋出錯誤
                throw new Error(`伺服器錯誤: ${response.status} ${response.statusText}`);
            }
            return response.json();
        })
        .then(data => {
            console.log('成功獲取數據:', data);

            // 清空「正在加載」的提示訊息
            reportContainer.innerHTML = '';

            // 建立報告元數據
            const metaDiv = document.createElement('div');
            metaDiv.className = 'report-meta';
            metaDiv.textContent = `報告生成時間：${data.report_generated_at}`;
            reportContainer.appendChild(metaDiv);

            // 建立市場摘要標題
            const summaryTitle = document.createElement('h2');
            summaryTitle.textContent = '市場摘要';
            reportContainer.appendChild(summaryTitle);

            // 遍歷市場數據並為每個市場建立一個卡片
            data.market_summary.forEach(market => {
                const card = document.createElement('div');
                card.className = 'market-card';

                const name = document.createElement('h3');
                name.textContent = market.name;

                const date = document.createElement('p');
                date.textContent = `日期: ${market.latest_date}`;

                const close = document.createElement('p');
                close.textContent = `收盤價: ${market.close}`;

                const change = document.createElement('p');
                const changeValue = parseFloat(market.change);
                change.textContent = `漲跌: ${market.change}`;
                // 根據漲跌設定顏色
                if (changeValue > 0) {
                    change.classList.add('positive');
                } else if (changeValue < 0) {
                    change.classList.add('negative');
                }

                const volume = document.createElement('p');
                volume.textContent = `成交量: ${market.volume}`;

                card.appendChild(name);
                card.appendChild(date);
                card.appendChild(close);
                card.appendChild(change);
                card.appendChild(volume);

                reportContainer.appendChild(card);
            });

        })
        .catch(error => {
            console.error('獲取報告時發生錯誤:', error);
            reportContainer.innerHTML = `<p class="loader" style="color: #c0392b;">加載報告失敗：${error.message}</p>`;
        });
});
