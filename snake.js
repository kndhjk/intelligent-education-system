const boardSize = 20;
let snake = [{ x: 11, y: 11 }];
let food = { x: 5, y: 5 };
let direction = { x: 0, y: 0 };
let gameInterval;

const gameBoard = document.getElementById("game-board");

function setup() {
    document.addEventListener("keydown", changeDirection);
    gameInterval = setInterval(gameLoop, 200);
    createBoard();
    placeFood();
}

function createBoard() {
    gameBoard.innerHTML = "";
    for (let i = 0; i < boardSize; i++) {
        for (let j = 0; j < boardSize; j++) {
            const cell = document.createElement("div");
            cell.classList.add("cell");
            gameBoard.appendChild(cell);
        }
    }
}

function placeFood() {
    const foodCell = gameBoard.children[food.y * boardSize + food.x];
    foodCell.classList.add("food");
}

function gameLoop() {
    if (isGameOver()) {
        endGame();
        return;
    }

    update();
    draw();
}

function isGameOver() {
    const head = snake[0];
    return (
        head.x < 0 || head.x >= boardSize ||
        head.y < 0 || head.y >= boardSize ||
        snake.slice(1).some(segment => segment.x === head.x && segment.y === head.y)
    );
}

function endGame() {
    clearInterval(gameInterval);
    alert("Game Over");
}

function update() {
    const head = { x: snake[0].x + direction.x, y: snake[0].y + direction.y };
    snake.unshift(head);

    if (head.x === food.x && head.y === food.y) {
        placeNewFood();
    } else {
        snake.pop();
    }
}

function draw() {
    const cells = document.querySelectorAll(".cell");
    cells.forEach(cell => {
        cell.classList.remove("snake");
        cell.classList.remove("food");
    });
    snake.forEach(segment => {
        const index = segment.y * boardSize + segment.x;
        cells[index].classList.add("snake");
    });
    placeFood();
}

function changeDirection(event) {
    switch (event.key) {
        case 'w':
            if (direction.y === 0) direction = { x: 0, y: -1 };
            break;
        case 's':
            if (direction.y === 0) direction = { x: 0, y: 1 };
            break;
        case 'a':
            if (direction.x === 0) direction = { x: -1, y: 0 };
            break;
        case 'd':
            if (direction.x === 0) direction = { x: 1, y: 0 };
            break;
    }
}

function placeNewFood() {
    let newFoodPos;
    do {
        newFoodPos = {
            x: Math.floor(Math.random() * boardSize),
            y: Math.floor(Math.random() * boardSize)
        };
    } while (snake.some(segment => segment.x === newFoodPos.x && segment.y === newFoodPos.y));
    
    food = newFoodPos;
}

setup();

function endGame() {
    clearInterval(gameInterval);
    showModal();
}

function showModal() {
    document.getElementById("modal").style.display = "block";
}

function resetGame() {
    document.getElementById("modal").style.display = "none";
    snake = [{ x: 11, y: 11 }];
    food = { x: 5, y: 5 };
    direction = { x: 0, y: 0 };
    gameInterval = setInterval(gameLoop, 200);
    createBoard();
    placeFood();
}

document.getElementById("restart-game").addEventListener("click", resetGame);

// ... 其他代码保持不变 ...


setup();
