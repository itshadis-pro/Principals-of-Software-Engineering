<!doctype html>
<html lang="en">
    <head>
        <meta charset="utf-8">
        <title>Brevet Control Times</title>
        <style>
            body {
                color: #1f2933;
                font-family: Arial, sans-serif;
                margin: 2rem auto;
                max-width: 900px;
            }

            h1 {
                margin-bottom: 0.5rem;
            }

            nav a {
                display: inline-block;
                margin: 0 0.75rem 1.5rem 0;
            }

            table {
                border-collapse: collapse;
                width: 100%;
            }

            th,
            td {
                border: 1px solid #d9e2ec;
                padding: 0.5rem;
                text-align: left;
            }

            th {
                background: #f0f4f8;
            }

            .empty,
            .error {
                border: 1px solid #d9e2ec;
                padding: 1rem;
            }

            .error {
                border-color: #d64545;
                color: #8a1f11;
            }
        </style>
    </head>
    <body>
        <h1>Brevet Control Times</h1>
        <nav>
            <a href="http://localhost:5001/listAll/json">All JSON</a>
            <a href="http://localhost:5001/listOpenOnly/csv">Open CSV</a>
            <a href="http://localhost:5001/listCloseOnly/csv">Close CSV</a>
        </nav>

        <?php
        $json = @file_get_contents('http://api/listAll/json');

        if ($json === false) {
            echo '<p class="error">Unable to reach the REST API container.</p>';
        } else {
            $data = json_decode($json, true);
            $brevets = $data['brevets'] ?? [];

            if (count($brevets) === 0) {
                echo '<p class="empty">No brevet control times are currently stored in MongoDB.</p>';
            } else {
                echo '<table>';
                echo '<thead><tr><th>Distance</th><th>Km</th><th>Location</th><th>Open</th><th>Close</th></tr></thead>';
                echo '<tbody>';

                foreach ($brevets as $brevet) {
                    $distance = htmlspecialchars((string)($brevet['distance'] ?? ''));
                    $controls = $brevet['controls'] ?? [];

                    foreach ($controls as $control) {
                        $km = htmlspecialchars((string)($control['km'] ?? ''));
                        $location = htmlspecialchars((string)($control['location'] ?? ''));
                        $open = htmlspecialchars((string)($control['open'] ?? ''));
                        $close = htmlspecialchars((string)($control['close'] ?? ''));

                        echo "<tr><td>$distance</td><td>$km</td><td>$location</td><td>$open</td><td>$close</td></tr>";
                    }
                }

                echo '</tbody></table>';
            }
        }
        ?>
    </body>
</html>
